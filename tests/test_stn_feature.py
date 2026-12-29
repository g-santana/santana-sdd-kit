"""Tests of plugins/stn/bin/stn-feature. Run from the repository root:

    python3 -m unittest discover -s tests
"""

import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "plugins", "stn", "bin", "stn-feature")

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


def git(cwd, *args):
    subprocess.run(["git", *args], cwd=cwd, env=ENV, check=True, capture_output=True)


def write(root, path, text):
    path = os.path.join(root, path)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as handle:
        handle.write(text)


def stn_feature(cwd, *args):
    result = subprocess.run([sys.executable, SCRIPT, *args], cwd=cwd, env=ENV, capture_output=True, text=True)
    return result.returncode, result.stdout, result.stderr


class StnFeatureTest(unittest.TestCase):
    """Two developers share a remote: features live in folders, on develop and on branches."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.base = folder.name
        origin = os.path.join(self.base, "origin.git")
        git(self.base, "init", "-q", "--bare", "-b", "master", origin)

        self.work = os.path.join(self.base, "work")
        git(self.base, "clone", "-q", origin, self.work)
        write(self.work, "README.md", "# app\n")
        git(self.work, "add", "-A")
        git(self.work, "commit", "-q", "-m", "chore: init")
        git(self.work, "push", "-q", "origin", "master")
        git(self.work, "switch", "-q", "-c", "develop")
        write(self.work, "features/001-alpha/README.md", "# Alpha\n")
        write(self.work, "features/wip/003-gamma/README.md", "# Gamma\n")
        write(self.work, "features/legacy-billing/README.md", "# Legacy billing\n")
        write(self.work, "docs/refined/delta/epic.md", "---\ntitle: Delta search\n---\n\n# Delta search\n")
        git(self.work, "add", "-A")
        git(self.work, "commit", "-q", "-m", "docs: features")
        git(self.work, "push", "-q", "-u", "origin", "develop")
        write(self.work, "docs/raw/delta.md", "---\ntitle: Delta search\nstatus: draft   # draft | ready\n---\n")

        other = os.path.join(self.base, "other")
        git(self.base, "clone", "-q", "-b", "develop", origin, other)
        write(other, "features/005-epsilon/README.md", "# Epsilon\n")
        git(other, "add", "-A")
        git(other, "commit", "-q", "-m", "docs: epsilon")
        git(other, "push", "-q", "origin", "develop")
        git(other, "switch", "-q", "-c", "feature/007-eta")
        git(other, "push", "-q", "origin", "feature/007-eta")

        git(self.work, "fetch", "-q", "origin")
        git(self.work, "branch", "feature/006-zeta")

    def test_next_id_counts_folders_develop_and_branches(self):
        # 001 and 003 are folders here, 005 is only on origin/develop,
        # 006 is a local branch and 007 a remote one.
        self.assertEqual(stn_feature(self.work, "next-id")[:2], (0, "008\n"))

    def test_next_id_from_a_subdirectory(self):
        self.assertEqual(stn_feature(os.path.join(self.work, "features"), "next-id")[:2], (0, "008\n"))

    def test_next_id_without_a_remote(self):
        empty = os.path.join(self.base, "empty")
        os.makedirs(empty)
        code, out, err = stn_feature(empty, "next-id")
        self.assertEqual((code, out), (0, "001\n"))
        self.assertIn("origin/develop not found", err)

    def test_list_shows_every_stage(self):
        code, out, _ = stn_feature(self.work, "list")
        self.assertEqual(code, 0)
        rows = [line.split() for line in out.splitlines()]
        self.assertEqual(rows[0], ["stage", "name", "title", "path"])
        self.assertEqual(
            [" ".join(row) for row in rows[1:]],
            [
                "discussed (draft) delta Delta search docs/raw/delta.md",
                "refined delta Delta search docs/refined/delta/epic.md",
                "in progress 003-gamma Gamma features/wip/003-gamma/README.md",
                "finished 001-alpha Alpha features/001-alpha/README.md",
                "documented legacy-billing Legacy billing features/legacy-billing/README.md",
            ],
        )

    def test_list_without_features(self):
        empty = os.path.join(self.base, "empty")
        os.makedirs(empty)
        self.assertEqual(stn_feature(empty, "list")[:2], (0, "no features found\n"))

    def test_base_follows_git_flow(self):
        cases = {
            "feature/004-search": "develop",
            "fix/login-timeout": "develop",
            "chore/docs-billing": "develop",
            "release/1.4.0": "master",
            "hotfix/cart-total": "master",
        }
        for branch, base in cases.items():
            with self.subTest(branch=branch):
                self.assertEqual(stn_feature(self.work, "base", branch)[:2], (0, base + "\n"))

    def test_base_of_the_current_branch(self):
        git(self.work, "switch", "-q", "feature/006-zeta")
        self.assertEqual(stn_feature(self.work, "base")[:2], (0, "develop\n"))

    def test_base_of_a_branch_outside_git_flow(self):
        code, out, err = stn_feature(self.work, "base")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("develop is not a git flow branch", err)
        git(self.work, "switch", "-q", "--detach")
        code, _, err = stn_feature(self.work, "base")
        self.assertEqual(code, 1)
        self.assertIn("no branch is checked out", err)


if __name__ == "__main__":
    unittest.main()
