"""Tests of plugins/stn/bin/stn-coverage. Run from the repository root:

    python3 -m unittest discover -s tests
"""

import os
import subprocess
import sys
import tempfile
import textwrap
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "plugins", "stn", "bin", "stn-coverage")

GO_PROFILE = """\
mode: atomic
example.com/todo/internal/auth/auth.go:10.2,12.3 4 1
example.com/todo/internal/auth/auth.go:14.2,15.3 2 0
example.com/todo/internal/api/api.go:5.2,9.3 4 3
example.com/todo/cmd/api/main.go:3.13,8.2 5 0
"""


class StnCoverageTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = folder.name

    def write(self, path, text=""):
        full = os.path.join(self.root, path)
        os.makedirs(os.path.dirname(full), exist_ok=True)
        with open(full, "w", encoding="utf-8") as handle:
            handle.write(textwrap.dedent(text))
        return full

    def run_tool(self, *args, stdin=None):
        result = subprocess.run(
            [sys.executable, SCRIPT, *args], cwd=self.root, input=stdin, capture_output=True, text=True
        )
        return result.returncode, result.stdout + result.stderr

    def expect(self, args, code, *needles, stdin=None):
        actual, output = self.run_tool(*args, stdin=stdin)
        self.assertEqual(actual, code, output)
        for needle in needles:
            self.assertIn(needle, output)
        return output

    def go_project(self, profile=GO_PROFILE):
        self.write("go.mod", "module example.com/todo\n\ngo 1.26\n")
        return self.write("cover.out", profile)

    def test_go_profile_counts_statements_of_the_component_and_the_changed_files(self):
        report = self.go_project()
        self.expect(
            [report, "--changed", "internal/auth/auth.go", "internal/api/api.go"],
            1,
            "whole component: 53.3% (8 of 15 statements): below 90%",
            "changed files (2): 80.0% (8 of 10 statements): below 90%",
            "66.6%  4/6          internal/auth/auth.go",
        )

    def test_exclusions_leave_files_out_of_both_measures(self):
        report = self.go_project(GO_PROFILE.replace(" 2 0\n", " 2 1\n"))
        self.expect(
            [report, "--changed", "internal/auth/auth.go", "cmd/api/main.go", "--exclude", "cmd/*/main.go"],
            0,
            "whole component: 100.0% (10 of 10 statements): passed",
            "changed files (1): 100.0% (6 of 6 statements): passed",
            "excluded: cmd/api/main.go (cmd/*/main.go)",
        )

    def test_go_blocks_repeated_by_coverpkg_are_merged(self):
        report = self.go_project(
            "mode: set\n"
            "example.com/todo/a.go:1.1,2.2 3 0\n"
            "example.com/todo/a.go:1.1,2.2 3 1\n"
            "mode: set\n"
            "example.com/todo/a.go:4.1,5.2 1 0\n"
            "other.org/lib/b.go:1.1,2.2 9 0\n"
        )
        self.expect([report], 1, "whole component: 75.0% (3 of 4 statements)", "outside the component, ignored: 1")

    def test_threshold_is_inclusive_and_the_percentage_is_never_rounded_up(self):
        report = self.write("lcov.info", "SF:src/a.ts\n" + "".join(f"DA:{n},{int(n <= 9)}\n" for n in range(1, 11)) + "end_of_record\n")
        self.write("src/a.ts")
        self.expect([report], 0, "whole component: 90.0% (9 of 10 lines): passed")
        lines = "".join(f"DA:{n},{int(n <= 8999)}\n" for n in range(1, 10001))
        report = self.write("lcov.info", "SF:src/a.ts\n" + lines + "end_of_record\n")
        self.expect([report], 1, "whole component: 89.9% (8999 of 10000 lines): below 90%")
        self.expect([report, "--threshold", "89.99"], 0, "threshold 89.99%")

    def test_lcov_reports_are_merged_and_resolve_absolute_paths(self):
        self.write("src/a.ts")
        unit = self.write("unit.info", "SF:src/a.ts\nDA:1,1\nDA:2,0\nDA:3,0\nend_of_record\n")
        e2e = self.write("e2e.info", f"SF:{os.path.join(self.root, 'src', 'a.ts')}\nDA:2,4\nend_of_record\n")
        self.expect([unit, e2e, "--changed", "src/a.ts"], 1, "2 reports (lcov)", "66.6% (2 of 3 lines)")

    def test_changed_files_come_from_standard_input_and_outside_files_are_ignored(self):
        self.write("api/src/a.ts")
        report = self.write("api/lcov.info", "SF:src/a.ts\nDA:1,1\nend_of_record\n")
        self.expect(
            [report, "--root", "api", "--changed", "-"],
            0,
            "changed files (1): 100.0% (1 of 1 lines): passed",
            "outside the component, ignored: web/b.ts",
            stdin="api/src/a.ts\nweb/b.ts\n",
        )

    def test_a_changed_file_missing_from_the_reports_fails_unless_it_has_no_code(self):
        report = self.go_project()
        self.expect(
            [report, "--changed", "internal/auth/errors.go", "--exclude", "cmd/**"],
            1,
            "missing from the reports: internal/auth/errors.go",
        )
        self.expect(
            [report, "--changed", "internal/auth/errors.go", "--no-code", "internal/auth/errors.go", "--threshold", "50"],
            0,
            "changed files (1): no executable code",
            "no code",
        )

    def test_cobertura_resolves_files_against_its_sources(self):
        self.write("app/main.py")
        report = self.write(
            "coverage.xml",
            f"""\
            <?xml version="1.0" ?>
            <coverage version="7.6.1">
              <sources><source>{os.path.join(self.root, "app")}</source></sources>
              <packages><package name="."><classes>
                <class name="main.py" filename="main.py">
                  <methods/>
                  <lines><line number="1" hits="1"/><line number="2" hits="0"/></lines>
                </class>
                <class name="empty.py" filename="__init__.py"><methods/><lines/></class>
              </classes></package></packages>
            </coverage>
            """,
        )
        self.expect(
            [report, "--changed", "app/main.py", "app/__init__.py"],
            1,
            "1 report (cobertura)",
            "changed files (2): 50.0% (1 of 2 lines)",
            "no code",
        )

    def test_jacoco_maps_packages_to_source_files_wherever_they_are(self):
        self.write("src/main/kotlin/auth/ApiKeys.kt", "package com.example.auth\n\nclass ApiKeys\n")
        self.write("src/main/java/com/example/App.java", "package com.example;\n")
        self.write("src/test/kotlin/auth/ApiKeysTest.kt", "package com.example.auth\n")
        report = self.write(
            "build/reports/jacoco.xml",
            """\
            <?xml version="1.0" encoding="UTF-8" standalone="yes"?>
            <!DOCTYPE report PUBLIC "-//JACOCO//DTD Report 1.1//EN" "report.dtd">
            <report name="api">
              <group name="api">
                <package name="com/example/auth">
                  <sourcefile name="ApiKeys.kt">
                    <line nr="3" mi="0" ci="5" mb="0" cb="0"/>
                    <line nr="4" mi="2" ci="0" mb="0" cb="0"/>
                    <line nr="5" mi="0" ci="0" mb="0" cb="0"/>
                  </sourcefile>
                </package>
                <package name="com/example">
                  <sourcefile name="App.java"><line nr="1" mi="3" ci="0" mb="0" cb="0"/></sourcefile>
                </package>
              </group>
            </report>
            """,
        )
        self.expect(
            [report, "--changed", "src/main/kotlin/auth/ApiKeys.kt", "--exclude", "**/App.java"],
            1,
            "1 report (jacoco)",
            "changed files (1): 50.0% (1 of 2 lines)",
            "excluded: src/main/java/com/example/App.java (**/App.java)",
        )

    def test_list_ranks_the_files_least_covered_first(self):
        report = self.go_project()
        output = self.expect([report, "--list"], 1, "files of the component, least covered first:")
        ranked = output.split("least covered first:")[1]
        self.assertLess(ranked.index("cmd/api/main.go"), ranked.index("internal/auth/auth.go"))
        self.assertLess(ranked.index("internal/auth/auth.go"), ranked.index("internal/api/api.go"))

    def test_reports_that_cannot_be_used_are_errors(self):
        self.expect(["absent.out"], 2, "cannot read absent.out")
        self.expect([self.write("x.txt", "hello\n")], 2, "not a Go profile, LCOV, Cobertura or JaCoCo report")
        self.expect([self.write("bad.out", "mode: set\nnot a block\n")], 2, "no go.mod")
        report = self.go_project("mode: set\nnot a block\n")
        self.expect([report], 2, "is not a Go coverage block")
        lcov = self.write("lcov.info", "SF:a.ts\nDA:1,1\nend_of_record\n")
        self.expect([self.go_project(), lcov], 2, "cannot be merged")
        self.expect([self.write("empty.xml", "<coverage><packages/></coverage>")], 1, "the reports measure no code")


if __name__ == "__main__":
    unittest.main()
