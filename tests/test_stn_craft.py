"""Tests of plugins/stn/bin/stn-craft. Run from the repository root:

    python3 -m unittest discover -s tests
"""

import json
import os
import re
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN = os.path.join(ROOT, "plugins", "stn", "bin")
SCRIPT = os.path.join(BIN, "stn-craft")
TASKS = os.path.join(BIN, "stn-tasks")
EXAMPLE = os.path.join(ROOT, "plugins", "stn", "schemas", "tasks.example.json")
PROGRESS = os.path.join(ROOT, "plugins", "stn", "skills", "plan", "templates", "progress.md")
FEATURE = "007-session-refresh"
WIP = f"features/wip/{FEATURE}"
STATE = f".stn/state/{FEATURE}.md"

# Isolate git from the machine and from the repository that runs the tests: none of its GIT_ variables,
# such as the GIT_DIR and GIT_INDEX_FILE that a git hook sets, no configuration, no signing, a fixed identity.
ENV = {
    **{name: value for name, value in os.environ.items() if not name.startswith("GIT_")},
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": "Test",
    "GIT_AUTHOR_EMAIL": "test@example.com",
    "GIT_COMMITTER_NAME": "Test",
    "GIT_COMMITTER_EMAIL": "test@example.com",
}


class Project:
    """A project on git flow, with a refined feature on develop."""

    def __init__(self, path):
        self.path = path
        os.makedirs(path)
        self.git("init", "-q", "-b", "master")
        self.write(".gitignore", "# stn: local only\ndocs/raw/\n.stn/\n")
        self.write("src/app.py", "print('hello')\n")
        self.commit("chore: start the project")
        self.git("switch", "-q", "-c", "develop")
        self.write("docs/refined/session-refresh/epic.md", "# Session refresh\n")
        self.commit("docs: refine session refresh")

    def git(self, *args):
        result = subprocess.run(["git", *args], cwd=self.path, env=ENV, check=True, capture_output=True, text=True)
        return result.stdout.strip()

    def write(self, name, text):
        path = os.path.join(self.path, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)

    def read(self, name):
        with open(os.path.join(self.path, name), encoding="utf-8") as handle:
            return handle.read()

    def exists(self, name):
        return os.path.exists(os.path.join(self.path, name))

    def commit(self, message):
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "--short", "HEAD")

    def run(self, *args):
        result = subprocess.run([sys.executable, SCRIPT, *args], cwd=self.path, env=ENV, capture_output=True, text=True)
        return result.returncode, result.stdout, result.stderr

    def open_feature(self, feature=FEATURE):
        self.git("switch", "-q", "-c", f"feature/{feature}")
        self.write(f"features/wip/{feature}/README.md", "# Session refresh\n")

    def plan(self, feature=FEATURE, layer_2=True, references=None):
        """The five documents of stn:plan, committed: the tasks of the schema example."""
        with open(EXAMPLE, encoding="utf-8") as handle:
            doc = json.load(handle)
        doc["feature"] = feature
        if not layer_2:
            next(task for task in doc["tasks"] if task["id"] == "TASK-004")["layer"] = 1
        if references:
            doc["tasks"][0]["references"] = references
        folder = f"features/wip/{feature}"
        self.write(f"{folder}/tasks.json", json.dumps(doc, indent=2))
        subprocess.run([sys.executable, TASKS, "sync", os.path.join(self.path, folder, "tasks.json")], check=True, capture_output=True)
        self.write(f"{folder}/functional-spec.md", "# Spec\n\nUS-1, US-2, AC-1, AC-2, AC-3, AC-4, BR-1, BR-2, EC-1\n")
        self.write(f"{folder}/technical-spec.md", "# Design\n\nDD-1, DD-3\n")
        with open(PROGRESS, encoding="utf-8") as handle:
            self.write(f"{folder}/progress.md", handle.read())
        return self.commit(f"docs({feature}): plan the feature")

    def complete(self, *tasks, feature=FEATURE):
        for task in tasks:
            subprocess.run([sys.executable, TASKS, "status", os.path.join(self.path, f"features/wip/{feature}/tasks.json"), task, "completed"],
                           check=True, capture_output=True)
        return self.commit(f"docs({feature}): complete {', '.join(tasks)}")

    def gate(self, layer, kind, commit, result="passed.", feature=FEATURE):
        path = f"features/wip/{feature}/progress.md"
        entry = f"\n### Layer {layer} gate: {kind}\n\n- **Commit**: {commit}\n- **Checks**: the checks.\n- **Result**: {result}\n"
        self.write(path, self.read(path) + entry)
        return self.commit(f"docs({feature}): record the layer {layer} {kind} gate")

    def change_code(self, text):
        self.write("src/app.py", text)
        return self.commit("feat: change the code")


class StnCraftTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.temp = folder.name
        self.project = Project(os.path.join(folder.name, "project"))

    def ok(self, *args):
        code, out, err = self.project.run(*args)
        self.assertEqual(code, 0, err)
        return out

    def refused(self, *args):
        code, out, err = self.project.run(*args)
        self.assertEqual(code, 1, out + err)
        return err

    def adopt(self):
        """A planned feature with its workflow state recorded through plan."""
        self.project.open_feature()
        self.ok("start", FEATURE, "--feature")
        self.project.plan()
        self.ok("done", FEATURE, "plan")

    def test_a_workflow_runs_its_steps_in_order_and_takes_the_id_of_its_feature(self):
        project = self.project
        self.assertEqual(self.ok("start", "session-refresh", "--source", "docs/refined/session-refresh"),
                         "state: .stn/state/session-refresh.md\nlast: none yet\nnext: classify\n"
                         "run: stn:classify docs/refined/session-refresh/\n")
        self.assertEqual(self.refused("done", "session-refresh", "plan"),
                         "stn-craft: the next step of session-refresh is classify, not plan\n")
        out = self.ok("done", "session-refresh", "classify", "--classification", "new", "--confidence", "0.12",
                      "--note", "Closest: 003-sessions.")
        self.assertIn("recorded classify\n", out)
        self.assertIn("next: open\nrun: stn:open docs/refined/session-refresh/ new\n", out)
        self.assertIn("features/wip/007-session-refresh/ does not exist",
                      self.refused("done", "session-refresh", "open", "--feature", FEATURE))
        project.open_feature()
        out = self.ok("done", "session-refresh", "open", "--feature", FEATURE)
        self.assertEqual(out, "recorded open\n"
                         f"state: {STATE}\nfeature: {FEATURE}, on feature/{FEATURE}\n"
                         f"last: open, {re.search(r'last: open, (.*)', out).group(1)}\nnext: plan\nrun: stn:plan {FEATURE}\n")
        self.assertFalse(project.exists(".stn/state/session-refresh.md"))
        text = project.read(STATE)
        self.assertIn("\nlast_step: open\n", text)
        self.assertIn("\nbranch: feature/007-session-refresh\n", text)
        self.assertIn("- [x] classify\n- [x] open\n- [ ] plan\n- [ ] implement, layer 1\n- [ ] test, layer 1\n"
                      "- [ ] build, layer 1\n- [ ] implement, test and build, layer 2, when the plan has layer 2 tasks\n"
                      "- [ ] review\n- [ ] close\n", text)
        self.assertRegex(text, r"\n- \d{4}-\d\d-\d\d \d\d:\d\d:\d\d UTC: classify: new, confidence 0\.12\. Closest: 003-sessions\.\n")
        self.assertRegex(text, r"\n- [^\n]* UTC: open: 007-session-refresh, on feature/007-session-refresh\n")

    def test_plan_needs_its_documents_valid_and_committed(self):
        project = self.project
        project.open_feature()
        self.assertIn("last: open", self.ok("start", FEATURE, "--feature"))
        self.assertIn("stn:plan has not written functional-spec.md, technical-spec.md, tasks.json, progress.md",
                      self.refused("done", FEATURE, "plan"))
        project.plan(references=["US-1", "BR-9"])
        self.assertIn(f"stn-craft: {WIP}/tasks.json does not pass stn-tasks check:\n{WIP}/tasks.json: 1 error\n"
                      "error: the tasks reference BR-9, which no spec defines\n",
                      self.refused("done", FEATURE, "plan"))
        project.plan()
        project.write(f"{WIP}/README.md", "# Session refresh\n\nMore.\n")
        self.assertIn("the feature documents are not committed yet: features/wip/007-session-refresh/README.md",
                      self.refused("done", FEATURE, "plan"))
        commit = project.commit("docs: more")
        out = self.ok("done", FEATURE, "plan")
        self.assertIn(f"next: implement, layer 1\nrun: stn:implement {FEATURE} 1\n", out)
        text = project.read(STATE)
        self.assertIn("- [x] plan\n- [ ] implement, layer 1\n- [ ] test, layer 1\n- [ ] build, layer 1\n"
                      "- [ ] implement, layer 2\n- [ ] test, layer 2\n- [ ] build, layer 2\n- [ ] review\n", text)
        self.assertRegex(text, rf"\n- [^\n]* UTC: plan: at {commit}\n")

    def test_a_layer_is_done_when_its_tasks_are_completed_and_its_gates_passed_and_are_fresh(self):
        project = self.project
        self.adopt()
        self.assertIn("implement, layer 1 is not done: TASK-001 (to do), TASK-002 (to do), TASK-003 (to do)",
                      self.refused("done", FEATURE, "implement", "1"))
        project.complete("TASK-001", "TASK-002", "TASK-003")
        self.assertIn(f"next: test, layer 1\nrun: stn:test {FEATURE} 1\n", self.ok("done", FEATURE, "implement", "1"))
        self.assertIn("progress.md has no layer 1 tests gate entry", self.refused("done", FEATURE, "test", "1"))
        measured = project.git("rev-parse", "--short", "HEAD")
        project.gate(1, "tests", measured, "failed: 2 tests of the refresh fail.")
        self.assertIn("the latest layer 1 tests gate entry did not pass: failed: 2 tests of the refresh fail.",
                      self.refused("done", FEATURE, "test", "1"))
        project.gate(1, "tests (after the fix)", measured)
        self.assertIn(f"next: build, layer 1\nrun: stn:build {FEATURE} 1\n", self.ok("done", FEATURE, "test", "1"))
        fixed = project.change_code("print('fixed by the build')\n")
        project.gate(1, "build", fixed)
        self.assertIn(f"the latest layer 1 tests gate entry, at {measured}, is stale: src/app.py changed since",
                      self.refused("done", FEATURE, "build", "1"))
        project.gate(1, "tests", fixed)
        self.assertIn(f"next: implement, layer 2\nrun: stn:implement {FEATURE} 2\n", self.ok("done", FEATURE, "build", "1"))
        self.assertIn(f"stn-craft: the next step of {FEATURE} is implement, layer 2, not review",
                      self.refused("done", FEATURE, "review"))
        project.complete("TASK-004")
        self.ok("done", FEATURE, "implement", "2")
        project.gate(2, "tests", "abcdef1")
        self.assertIn("records abcdef1, which is not a commit of this repository", self.refused("done", FEATURE, "test", "2"))

    def test_a_gate_is_stale_once_the_code_changes_even_before_a_commit(self):
        project = self.project
        self.adopt()
        project.complete("TASK-001", "TASK-002", "TASK-003")
        self.ok("done", FEATURE, "implement", "1")
        project.gate(1, "tests", project.git("rev-parse", "--short", "HEAD"))
        project.write("src/app.py", "print('changed, not committed')\n")
        self.assertIn("is stale: src/app.py changed since", self.refused("done", FEATURE, "test", "1"))

    def test_the_layer_2_steps_run_only_when_the_plan_has_layer_2_tasks(self):
        project = self.project
        project.open_feature()
        self.ok("start", FEATURE, "--feature")
        project.plan(layer_2=False)
        self.ok("done", FEATURE, "plan")
        project.complete("TASK-001", "TASK-002", "TASK-003", "TASK-004")
        self.ok("done", FEATURE, "implement", "1")
        measured = project.gate(1, "tests", project.git("rev-parse", "--short", "HEAD"))
        project.gate(1, "build", measured)
        self.ok("done", FEATURE, "test", "1")
        self.assertIn(f"next: review\nrun: stn:review {FEATURE}\n", self.ok("done", FEATURE, "build", "1"))
        text = project.read(STATE)
        self.assertIn("- [x] build, layer 1\n- [ ] review\n- [ ] close\n", text)
        self.assertNotIn("layer 2", text)

    def test_review_names_the_perspectives_left_and_close_deletes_the_state(self):
        project = self.project
        project.open_feature()
        self.ok("start", FEATURE, "--feature")
        project.plan(layer_2=False)
        self.ok("done", FEATURE, "plan")
        project.complete("TASK-001", "TASK-002", "TASK-003", "TASK-004")
        self.ok("done", FEATURE, "implement", "1")
        measured = project.git("rev-parse", "--short", "HEAD")
        project.gate(1, "tests", measured)
        project.gate(1, "build", measured)
        self.ok("done", FEATURE, "test", "1")
        self.ok("done", FEATURE, "build", "1")
        project.complete("TASK-005")
        self.assertIn(f"next: review\nrun: stn:review {FEATURE} performance\nrun: stn:review {FEATURE} security\n",
                      self.ok("next", FEATURE))
        self.assertIn("review is not done: Performance review (to do), Security review (to do)",
                      self.refused("done", FEATURE, "review"))
        project.complete("TASK-006", "TASK-007")
        self.assertIn(f"next: close\nrun: stn:close {FEATURE}\n", self.ok("done", FEATURE, "review"))
        self.assertIn("review is already recorded", self.ok("done", FEATURE, "review"))
        self.assertIn("is not archived in features/007-session-refresh/ yet", self.refused("done", FEATURE, "close"))
        project.git("mv", WIP, f"features/{FEATURE}")
        self.assertIn("the archived feature is not committed yet", self.refused("done", FEATURE, "close"))
        project.commit(f"docs({FEATURE}): close the feature")
        self.assertEqual(self.ok("done", FEATURE, "close"), f"the workflow of {FEATURE} is finished: {STATE} is deleted\n")
        self.assertFalse(project.exists(STATE))
        self.assertIn(f"there is no workflow state {STATE}", self.refused("next", FEATURE))

    def test_a_description_is_kept_as_it_was_given(self):
        project = self.project
        project.write("features/003-sessions/README.md", "# Sessions\n")
        project.commit("docs: document the sessions")
        description = "Renovar a sessão com um `refresh token`.\n\n## Regras\n\n```\nrotate on use\n```"
        path = os.path.join(self.temp, "description.md")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(description + "\n\n")
        out = self.ok("start", "session-refresh", "--description-file", path)
        self.assertIn("run: stn:classify <the description under Source in .stn/state/session-refresh.md>\n", out)
        out = self.ok("done", "session-refresh", "classify", "--classification", "existing", "--confidence", "0.97",
                      "--match", "features/003-sessions/")
        self.assertIn("run: stn:open <the description under Source in .stn/state/session-refresh.md> existing 003-sessions\n", out)
        text = project.read(".stn/state/session-refresh.md")
        self.assertIn(f"\n## Source\n\n````text\n{description}\n````\n\n## Log\n", text)
        self.assertIn("\nsource: description\n", text)
        self.assertIn("\nmatch: 003-sessions\n", text)
        out = self.ok("done", "session-refresh", "classify", "--classification", "existing")
        self.assertIn("classify is already recorded", out)
        self.assertIn(f"\n## Source\n\n````text\n{description}\n````\n", project.read(".stn/state/session-refresh.md"))

    def test_a_note_goes_to_the_log_and_leaves_the_step_as_it_was(self):
        self.ok("start", "session-refresh", "--source", "docs/refined/session-refresh")
        self.assertEqual(self.ok("note", "session-refresh", "classify: ambiguous, 0.60, match 003-sessions.\nAsked: change or new?"),
                         "noted in .stn/state/session-refresh.md\n")
        text = self.project.read(".stn/state/session-refresh.md")
        self.assertRegex(text, r"\n- [^\n]* UTC: classify: ambiguous, 0\.60, match 003-sessions\. Asked: change or new\?\n$")
        self.assertIn("\nlast_step: none\n", text)
        self.assertIn("next: classify\n", self.ok("next", "session-refresh"))
        code, out, err = self.project.run("note", "session-refresh", " ")
        self.assertEqual(code, 2)
        self.assertIn("the note is empty", err)

    def test_open_is_new_when_the_existing_match_has_no_feature_folder(self):
        self.ok("start", "session-refresh", "--source", "docs/refined/session-refresh/")
        out = self.ok("done", "session-refresh", "classify", "--classification", "existing", "--match", "src/app.py")
        self.assertIn("run: stn:open docs/refined/session-refresh/ new\n", out)

    def test_start_refuses_a_second_workflow_and_warns_when_the_state_is_not_ignored(self):
        project = self.project
        project.write(".gitignore", "docs/raw/\n")
        project.commit("chore: track the local files")
        code, out, err = project.run("start", "session-refresh", "--source", "docs/refined/session-refresh")
        self.assertEqual(code, 0, err)
        self.assertIn("stn-craft: warning: .stn/ is not in .gitignore", err)
        self.assertIn(".stn/state/session-refresh.md already exists: resume that workflow",
                      self.refused("start", "session-refresh", "--source", "docs/refined/session-refresh"))
        self.assertIn("an ambiguous classification is the user's to settle",
                      self.refused("done", "session-refresh", "classify", "--classification", "ambiguous"))
        self.assertIn("docs/refined/nothing does not exist", self.refused("start", "nothing", "--source", "docs/refined/nothing"))
        code, out, err = project.run("start", "Session Refresh", "--source", "docs/refined/session-refresh")
        self.assertEqual(code, 2)
        self.assertIn("is neither a feature id nor a slug", err)
        code, out, err = project.run("done", "session-refresh", "implement")
        self.assertEqual(code, 2)
        self.assertIn("implement needs its layer", err)

    def test_the_steps_after_open_run_on_the_branch_of_the_feature(self):
        project = self.project
        project.write(f"{WIP}/README.md", "# Session refresh\n")
        self.assertIn("develop is checked out, not the branch of the feature, feature/007-session-refresh",
                      self.refused("start", FEATURE, "--feature"))
        project.open_feature()
        self.ok("start", FEATURE, "--feature")
        project.plan()
        project.git("switch", "-q", "develop")
        self.assertIn(f"the workflow of {FEATURE} runs on feature/{FEATURE}: switch to it first",
                      self.refused("done", FEATURE, "plan"))

    def test_status_lists_the_workflows_the_features_in_progress_and_the_open_releases(self):
        project = self.project
        origin = os.path.join(self.temp, "origin.git")
        subprocess.run(["git", "init", "-q", "--bare", origin], env=ENV, check=True)
        project.git("remote", "add", "origin", origin)
        project.git("push", "-q", "origin", "master", "develop")
        project.git("switch", "-q", "-c", "feature/008-export")
        project.write("features/wip/008-export/README.md", "# Export\n")
        project.plan(feature="008-export")
        project.gate(1, "tests", project.git("rev-parse", "--short", "HEAD"), feature="008-export")
        project.git("push", "-q", "origin", "feature/008-export")
        project.git("switch", "-q", "develop")
        project.git("branch", "-q", "-D", "feature/008-export")
        project.git("switch", "-q", "-c", "feature/delivered")
        project.write("src/delivered.py", "print('delivered')\n")
        project.commit("feat: deliver something")
        project.git("switch", "-q", "develop")
        project.git("branch", "-q", "fix/merged")
        project.git("switch", "-q", "-c", "chore/docs-billing")
        project.write("features/billing/README.md", "# Billing\n")
        project.commit("docs(billing): document the existing feature")
        project.git("switch", "-q", "develop")
        project.git("switch", "-q", "-c", "release/0.3.0")
        project.git("push", "-q", "origin", "release/0.3.0")
        project.git("switch", "-q", "develop")
        project.git("branch", "-q", "-D", "release/0.3.0")
        self.adopt()
        path = os.path.join(self.temp, "description.md")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("Filtrar a busca por data.\n")
        self.ok("start", "search-filters", "--description-file", path)
        out = re.sub(r"\d{4}-\d\d-\d\d \d\d:\d\d UTC", "<time>", self.ok("status"))
        self.assertEqual(out, "\n".join([
            "Workflows, in .stn/state/:",
            f"- {FEATURE}: {FEATURE}, on feature/{FEATURE}; last step plan, <time>; next implement, layer 1",
            "- search-filters: not opened yet, from description; last step none yet, <time>; next classify",
            "",
            "Features in progress, in features/wip/ on the branches:",
            f"- {FEATURE}, on feature/{FEATURE} (checked out): 0 of 7 tasks completed (layer 1: 0 of 3, layer 2: 0 of 1, layer 3: 0 of 3)",
            "  gates: none run yet",
            f"  workflow: {STATE}",
            "- 008-export, on origin/feature/008-export (only on origin): 0 of 7 tasks completed (layer 1: 0 of 3, layer 2: 0 of 1, layer 3: 0 of 3)",
            f"  gates: layer 1 tests passed at {project.git('rev-parse', '--short', 'origin/feature/008-export~1')}",
            "  workflow: no stn:craft state",
            "",
            "Branches not merged into their base, besides those of the features in progress:",
            "- chore/docs-billing, into develop",
            "- feature/delivered, into develop",
            "- origin/release/0.3.0, into master",
            "",
        ]))


if __name__ == "__main__":
    unittest.main()
