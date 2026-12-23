"""Tests of plugins/stn/bin/stn-tests. Run from the repository root:

    python3 -m unittest discover -s tests
"""

import json
import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "plugins", "stn", "bin", "stn-tests")
PACKAGE = "example.com/todo/internal/auth"


def events(*items):
    """go test -json lines from (action, test, output) items of one package."""
    lines = []
    for action, test, output in items:
        event = {"Action": action, "Package": PACKAGE}
        if test:
            event["Test"] = test
        if output:
            event["Output"] = output
        lines.append(json.dumps(event))
    return "\n".join(lines) + "\n"


class StnTestsTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name

    def write(self, name, text):
        path = os.path.join(self.folder, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(textwrap.dedent(text))
        return path

    def expect(self, args, code, *needles):
        result = subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)
        output = result.stdout + result.stderr
        self.assertEqual(result.returncode, code, output)
        for needle in needles:
            self.assertIn(needle, output)
        return output

    def test_go_subtests_count_as_tests_and_failures_show_their_output(self):
        report = self.write("test.json", "go: downloading example.com/x v1.0.0\n" + events(
            ("run", "TestAdd", None),
            ("run", "TestAdd/zero", None),
            ("pass", "TestAdd/zero", None),
            ("run", "TestAdd/bad", None),
            ("output", "TestAdd/bad", "=== RUN   TestAdd/bad\n"),
            ("output", "TestAdd/bad", "    add_test.go:12: Add(1, 1) = 2, want 3\n"),
            ("fail", "TestAdd/bad", None),
            ("fail", "TestAdd", None),
            ("run", "TestSkip", None),
            ("skip", "TestSkip", None),
            ("fail", None, None),
        ))
        output = self.expect(
            [report],
            1,
            "tests: 3 run: 1 passed, 1 failed, 1 skipped",
            f"failed: {PACKAGE} TestAdd/bad\n    add_test.go:12: Add(1, 1) = 2, want 3",
        )
        self.assertNotIn("=== RUN", output)
        self.assertNotIn("package failed", output)

    def test_a_parent_test_that_fails_on_its_own_counts_as_a_failure(self):
        report = self.write("test.json", events(
            ("run", "TestFlow", None),
            ("run", "TestFlow/step", None),
            ("pass", "TestFlow/step", None),
            ("output", "TestFlow", "    flow_test.go:30: cleanup failed\n"),
            ("fail", "TestFlow", None),
            ("fail", None, None),
        ))
        self.expect([report], 1, "tests: 2 run: 1 passed, 1 failed", "cleanup failed")

    def test_races_tests_that_never_finished_and_broken_packages_are_reported(self):
        report = self.write("test.json", events(
            ("run", "TestCache", None),
            ("output", "TestCache", "WARNING: DATA RACE\n"),
            ("output", "TestCache", "Write at 0x00c by goroutine 8:\n"),
            ("fail", "TestCache", None),
            ("run", "TestHang", None),
            ("output", None, "panic: test timed out after 10m0s\n"),
            ("fail", None, None),
        ) + json.dumps({"Action": "build-output", "ImportPath": "example.com/todo/internal/api [example.com/todo/internal/api.test]", "Output": "api.go:3: undefined: x\n"}) + "\n"
          + json.dumps({"Action": "fail", "Package": "example.com/todo/internal/api", "FailedBuild": "example.com/todo/internal/api [example.com/todo/internal/api.test]"}) + "\n")
        self.expect(
            [report],
            1,
            f"data races: {PACKAGE} TestCache",
            f"failed: {PACKAGE} TestHang\n    the test did not finish",
            "package failed: example.com/todo/internal/api (build failed)\n    api.go:3: undefined: x",
        )

    def test_junit_files_and_directories_add_up(self):
        pytest = self.write("pytest.xml", """\
            <?xml version="1.0" encoding="utf-8"?>
            <testsuites><testsuite name="pytest" tests="3">
              <testcase classname="tests.test_auth" name="test_rejects_unknown_key"/>
              <testcase classname="tests.test_auth" name="test_accepts_key">
                <failure message="AssertionError: wrong status&#10;assert 401 == 200">def test_accepts_key():
            &gt;       assert response.status_code == 200</failure>
              </testcase>
              <testcase classname="tests.test_auth" name="test_later"><skipped message="todo"/></testcase>
            </testsuite></testsuites>
            """)
        self.write("gradle/test/TEST-com.example.AuthTest.xml", """\
            <testsuite name="com.example.AuthTest" tests="2">
              <testcase name="rejects()" classname="com.example.AuthTest"/>
              <testcase name="crashes()" classname="com.example.AuthTest"><error message="NullPointerException"/></testcase>
            </testsuite>
            """)
        self.write("gradle/test/binary/output.bin", "not xml")
        self.expect(
            [pytest, os.path.join(self.folder, "gradle")],
            1,
            "tests: 5 run: 2 passed, 2 failed, 1 skipped",
            "failed: tests.test_auth.test_accepts_key\n    AssertionError: wrong status\n    assert 401 == 200\n",
            "failed: com.example.AuthTest.crashes()\n    NullPointerException",
        )

    def test_a_clean_run_passes(self):
        report = self.write("test.json", events(("run", "TestOK", None), ("pass", "TestOK", None), ("pass", None, None)))
        self.expect([report], 0, "tests: 1 run: 1 passed, 0 failed, 0 skipped")

    def test_no_test_and_unreadable_reports(self):
        self.expect([self.write("none.json", events(("skip", None, "?   pkg [no test files]\n")))], 1, "no test ran")
        self.expect([self.write("x.txt", "hello\n")], 2, "not go test -json output")
        self.expect([self.write("bad.xml", "<html/>")], 2, "not a JUnit XML report")
        self.expect([os.path.join(self.folder, "absent.json")], 2, "cannot read")
        os.makedirs(os.path.join(self.folder, "empty"))
        self.expect([os.path.join(self.folder, "empty")], 2, "no XML report")


if __name__ == "__main__":
    unittest.main()
