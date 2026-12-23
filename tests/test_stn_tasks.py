"""Tests of plugins/stn/bin/stn-tasks. Run from the repository root:

    python3 -m unittest discover -s tests
"""

import copy
import json
import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "plugins", "stn", "bin", "stn-tasks")
EXAMPLE = os.path.join(ROOT, "plugins", "stn", "schemas", "tasks.example.json")


def run(*args):
    result = subprocess.run([sys.executable, SCRIPT, *args], capture_output=True, text=True)
    return result.returncode, result.stdout + result.stderr


def task(doc, task_id):
    return next(item for item in doc["tasks"] if item["id"] == task_id)


class StnTasksTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        with open(EXAMPLE, encoding="utf-8") as handle:
            self.example = json.load(handle)

    def write(self, doc, name="tasks.json"):
        path = os.path.join(self.folder, name)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(doc if isinstance(doc, str) else json.dumps(doc, indent=2))
        return path

    def mutated(self, change):
        doc = copy.deepcopy(self.example)
        change(doc)
        return doc

    def expect(self, args, code, *needles):
        actual, output = run(*args)
        self.assertEqual(actual, code, output)
        for needle in needles:
            self.assertIn(needle, output)
        return output

    def test_example_is_valid(self):
        self.expect(["check", EXAMPLE], 0, "valid (7 tasks: 3 local, 1 remote, 3 quality; 0 completed)")

    def test_example_is_in_sync_format(self):
        with open(EXAMPLE, encoding="utf-8") as example:
            path = self.write(example.read())
        self.expect(["sync", path], 0)
        with open(path, encoding="utf-8") as synced, open(EXAMPLE, encoding="utf-8") as example:
            self.assertEqual(synced.read(), example.read())

    def test_rejects_bad_structure(self):
        cases = {
            "unknown top-level key": lambda d: d.update(extra=1),
            "missing dependency_graph": lambda d: d.pop("dependency_graph"),
            "feature not kebab-case": lambda d: d.update(feature="007_Session"),
            "tasks not a list": lambda d: d.update(tasks={}),
            "unknown task key": lambda d: task(d, "TASK-001").update(owner="x"),
            "missing task key": lambda d: task(d, "TASK-001").pop("files"),
            "TASK-000": lambda d: task(d, "TASK-001").update(id="TASK-000"),
            "blank title": lambda d: task(d, "TASK-001").update(title="  "),
            "unknown status": lambda d: task(d, "TASK-001").update(status="done"),
            "layer 4": lambda d: task(d, "TASK-001").update(layer=4),
            "boolean layer": lambda d: task(d, "TASK-001").update(layer=True),
            "unknown complexity": lambda d: task(d, "TASK-001").update(complexity="huge"),
            "absolute path": lambda d: task(d, "TASK-001")["files"].append("/etc/passwd"),
            "parent segment": lambda d: task(d, "TASK-001")["files"].append("a/../b.go"),
            "backslash": lambda d: task(d, "TASK-001")["files"].append("internal\\x.go"),
            "drive letter": lambda d: task(d, "TASK-001")["files"].append("C:/x.go"),
            "repeated file": lambda d: task(d, "TASK-002")["files"].append("internal/session/service.go"),
            "criterion without prefix": lambda d: task(d, "TASK-001")["acceptance_criteria"].append("build passes"),
            "no criteria": lambda d: task(d, "TASK-001").update(acceptance_criteria=[]),
            "unknown reference family": lambda d: task(d, "TASK-001")["references"].append("XYZ-1"),
            "depends_on not a list": lambda d: task(d, "TASK-002").update(depends_on="TASK-001"),
        }
        for label, change in cases.items():
            with self.subTest(label):
                self.expect(["check", self.write(self.mutated(change))], 1, "error:")

    def test_rejects_broken_rules(self):
        cases = {
            "fourth layer 3 task": (
                lambda d: d["tasks"].append({**copy.deepcopy(task(d, "TASK-007")), "id": "TASK-008"}),
                "layer 3 must hold",
            ),
            "missing security review": (lambda d: d["tasks"].remove(task(d, "TASK-007")), "layer 3 must hold"),
            "layer 3 task with dependencies": (
                lambda d: task(d, "TASK-005").update(depends_on=["TASK-001"]),
                "has no depends_on",
            ),
            "gap in ids": (lambda d: task(d, "TASK-003").update(id="TASK-009"), "ids must run from TASK-001"),
            "criteria numbered like the spec": (
                lambda d: task(d, "TASK-001").update(acceptance_criteria=["AC-7: x", "AC-8: y", "GATE: build passes"]),
                "numbered AC-1, AC-2... within the task",
            ),
            "criteria out of order": (
                lambda d: task(d, "TASK-001").update(acceptance_criteria=["AC-2: x", "AC-1: y"]),
                "numbered AC-1, AC-2... within the task",
            ),
            "unknown dependency": (lambda d: task(d, "TASK-002").update(depends_on=["TASK-042"]), "does not exist"),
            "self dependency": (lambda d: task(d, "TASK-002").update(depends_on=["TASK-002"]), "depends on itself"),
            "dependency on a higher layer": (
                lambda d: task(d, "TASK-003").update(depends_on=["TASK-004"]),
                "higher layer",
            ),
            "cycle": (lambda d: task(d, "TASK-001").update(depends_on=["TASK-003"]), "dependency cycle"),
            "stale stats": (lambda d: task(d, "TASK-001").update(status="completed"), "stats are out of date"),
            "stale graph": (
                lambda d: task(d, "TASK-003").update(depends_on=["TASK-001"]),
                "dependency_graph is out of date",
            ),
        }
        for label, (change, needle) in cases.items():
            with self.subTest(label):
                self.expect(["check", self.write(self.mutated(change))], 1, needle)

    def test_unreadable_input(self):
        self.expect(["check", self.write("{not json")], 1, "not valid JSON")
        self.expect(["check", os.path.join(self.folder, "missing.json")], 2, "cannot read")

    def test_sync_recomputes_and_is_idempotent(self):
        def change(doc):
            task(doc, "TASK-001").update(status="completed")
            task(doc, "TASK-003").update(depends_on=["TASK-001"])

        path = self.write(self.mutated(change))
        self.expect(["sync", path], 0, "1 completed")
        with open(path, encoding="utf-8") as handle:
            first = handle.read()
        synced = json.loads(first)
        self.assertEqual(
            synced["dependency_graph"]["by_layer"]["1"],
            {"level_0": ["TASK-001"], "level_1": ["TASK-002", "TASK-003"]},
        )
        self.assertEqual(synced["stats"]["done"], 1)
        self.expect(["sync", path], 0)
        with open(path, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), first)

    def test_sync_refuses_a_cycle(self):
        path = self.write(self.mutated(lambda d: task(d, "TASK-001").update(depends_on=["TASK-003"])))
        self.expect(["sync", path], 1, "cannot sync", "dependency cycle")

    def test_next_follows_the_layers(self):
        self.expect(["next", EXAMPLE], 0, "layer 1: 1 task can be worked on now\nTASK-001")

        def finish_layer_1(doc):
            for task_id in ("TASK-001", "TASK-002", "TASK-003"):
                task(doc, task_id).update(status="completed")

        path = self.write(self.mutated(finish_layer_1))
        self.expect(["sync", path], 0)
        self.expect(["next", path], 0, "layer 2: 1 task can be worked on now\nTASK-004")

    def test_status_moves_a_task_and_updates_the_stats(self):
        path = self.write(self.example)
        self.expect(["status", path, "TASK-001", "in progress"], 0, "TASK-001: to do -> in progress (0 of 7 completed)")
        self.expect(["status", path, "TASK-001", "completed"], 0, "TASK-001: in progress -> completed (1 of 7 completed)")
        self.expect(["check", path], 0, "1 completed")
        self.expect(["status", path, "TASK-002", "in-progress"], 0, "TASK-002: to do -> in progress")
        self.expect(["status", path, "TASK-001", "to do"], 0, "TASK-001: completed -> to do (0 of 7 completed)")

    def test_status_refuses_to_start_a_blocked_task(self):
        path = self.write(self.example)
        self.expect(["status", path, "TASK-002", "in progress"], 1, "TASK-002 cannot be in progress before TASK-001 is completed")
        self.expect(
            ["status", path, "TASK-005", "completed"],
            1,
            "TASK-005 cannot be completed before TASK-001, TASK-002, TASK-003, TASK-004 are completed",
        )
        with open(path, encoding="utf-8") as handle:
            self.assertEqual(json.load(handle), self.example)

    def test_status_rejects_bad_input(self):
        path = self.write(self.example)
        self.expect(["status", path, "TASK-042", "completed"], 1, "TASK-042 is not a task")
        self.expect(["status", path, "TASK-001", "done"], 2, "invalid choice")
        stale = self.write(self.mutated(lambda d: task(d, "TASK-001").update(status="completed")), "stale.json")
        self.expect(["status", stale, "TASK-002", "in progress"], 1, "stats are out of date")

    def test_spec_traceability(self):
        functional = self.write(
            "### US-1\n- AC-1\n- AC-2\n- AC-3\n### US-2\n- AC-4\n- AC-5\n- BR-1, BR-2\n- EC-1\n- EC-2\n",
            "functional-spec.md",
        )
        technical = self.write("### DD-1\n### DD-3\n", "technical-spec.md")
        self.expect(
            ["check", EXAMPLE, "--spec", functional, "--spec", technical],
            1,
            "error: AC-5 is not implemented by any task",
            "warning: EC-2 is not referenced by any task",
        )
        traced = self.write("US-1 US-2 AC-1 AC-2 AC-3 AC-4 BR-1 BR-2 EC-1\n", "traced.md")
        self.expect(["check", EXAMPLE, "--spec", traced, "--spec", technical], 0, "valid")
        partial = self.write("US-1 AC-1\n", "partial.md")
        self.expect(["check", EXAMPLE, "--spec", partial], 1, "which no spec defines")


if __name__ == "__main__":
    unittest.main()
