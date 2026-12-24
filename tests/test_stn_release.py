"""Tests of plugins/stn/bin/stn-release. Run from the repository root:

    python3 -m unittest discover -s tests
"""

import os
import subprocess
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SCRIPT = os.path.join(ROOT, "plugins", "stn", "bin", "stn-release")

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

PREAMBLE = """# Changelog

All notable changes to this project are documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
"""


class Repo:
    """A git repository with helpers to commit, branch and merge."""

    def __init__(self, path):
        self.path = path
        self.files = 0
        os.makedirs(path)
        self.git("init", "-q", "-b", "master")

    def git(self, *args):
        result = subprocess.run(["git", *args], cwd=self.path, env=ENV, check=True, capture_output=True, text=True)
        return result.stdout.strip()

    def commit(self, message):
        self.files += 1
        with open(os.path.join(self.path, f"file-{self.files}.txt"), "w", encoding="utf-8") as handle:
            handle.write(message + "\n")
        self.git("add", "-A")
        self.git("commit", "-q", "-m", message)
        return self.git("rev-parse", "HEAD")

    def merge(self, branch, *paragraphs):
        args = [item for paragraph in paragraphs for item in ("-m", paragraph)]
        self.git("merge", "-q", "--no-ff", *args, branch)
        return self.git("rev-parse", "HEAD")

    def short(self, rev):
        return self.git("log", "-1", "--format=%h", rev)

    def run(self, *args):
        result = subprocess.run([sys.executable, SCRIPT, *args], cwd=self.path, env=ENV, capture_output=True, text=True)
        return result.returncode, result.stdout, result.stderr

    def read(self, name="CHANGELOG.md"):
        with open(os.path.join(self.path, name), encoding="utf-8") as handle:
            return handle.read()

    def write(self, name, text):
        path = os.path.join(self.path, name)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        return path


class StnReleaseTest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = folder.name
        self.count = 0

    def repo(self, tag="v1.2.3"):
        self.count += 1
        repo = Repo(os.path.join(self.folder, f"repo-{self.count}"))
        repo.commit("chore: init")
        if tag:
            repo.git("tag", "-a", tag, "-m", tag)
        repo.git("switch", "-q", "-c", "develop")
        return repo

    def feature(self, repo):
        """develop gets a merged pull request, a squashed one, a chore and a commit outside Conventional Commits."""
        repo.git("switch", "-q", "-c", "feature/007-session-refresh")
        first = repo.commit("feat(session): refresh the token")
        second = repo.commit("test(session): cover the refresh")
        repo.git("switch", "-q", "develop")
        repo.merge(
            "feature/007-session-refresh",
            "Merge pull request #42 from me/feature/007-session-refresh",
            "feat(session): refresh the session without logging in again",
        )
        squashed = repo.commit("fix(todos): refuse a title over 200 characters (#45)")
        chore = repo.commit("chore: tidy the scripts")
        loose = repo.commit("Update the readme")
        return [repo.short(rev) for rev in (first, second, squashed, chore, loose)]

    def test_changes_lists_pull_requests_and_commits(self):
        repo = self.repo()
        first, second, squashed, chore, loose = self.feature(repo)
        self.assertEqual(
            repo.run("changes", "master", "develop"),
            (
                0,
                "Changes in master..develop: 4 changes in 5 commits.\n"
                "Last release: v1.2.3. Next version: 1.3.0 (minor: a feat).\n"
                "\n"
                "Added\n"
                "- feat(session): refresh the session without logging in again\n"
                f"  pull request #42, branch feature/007-session-refresh; commits {first} {second}\n"
                "\n"
                "Fixed\n"
                "- fix(todos): refuse a title over 200 characters\n"
                f"  pull request #45; commit {squashed}\n"
                "\n"
                "Unclassified: not Conventional Commits, or of no known type: decide each one\n"
                "- Update the readme\n"
                f"  commit {loose}\n"
                "\n"
                "Internal: left out of the changelog unless its users see the change\n"
                "- chore: tidy the scripts\n"
                f"  commit {chore}\n",
                "",
            ),
        )

    def test_next_follows_the_commits(self):
        repo = self.repo()
        self.feature(repo)
        self.assertEqual(repo.run("next", "master", "develop"), (0, "1.3.0\n", "stn-release: last release v1.2.3; minor: a feat\n"))
        cases = {
            "fix: round the total": "1.2.4",
            "docs: explain the options": "1.2.4",
            "fix: drop the legacy option\n\nBREAKING CHANGE: the --legacy option is gone,\nuse --mode instead.": "2.0.0",
            "feat(api)!: drop the v1 endpoints": "2.0.0",
        }
        for message, version in cases.items():
            with self.subTest(message=message):
                repo.git("switch", "-q", "-C", "case", "master")
                repo.commit(message)
                code, out, _ = repo.run("next", "master", "case")
                self.assertEqual((code, out), (0, version + "\n"))
        code, out, _ = repo.run("changes", "master", "case")
        self.assertIn("Changed\n- BREAKING feat(api)!: drop the v1 endpoints\n", out)
        repo.git("switch", "-q", "-C", "case", "master")
        repo.commit("fix: drop the legacy option\n\nBREAKING CHANGE: the --legacy option is gone,\nuse --mode instead.\nRefs: #12")
        code, out, _ = repo.run("changes", "master", "case")
        self.assertIn(
            "- BREAKING fix: drop the legacy option\n"
            f"  commit {repo.short('case')}\n"
            "  BREAKING CHANGE: the --legacy option is gone, use --mode instead.\n",
            out,
        )

    def test_next_while_the_version_is_0_y_z(self):
        repo = self.repo(tag="v0.4.1")
        for message, version in {"feat!: rename the flags": "0.5.0", "feat: add a flag": "0.5.0", "fix: parse the flag": "0.4.2"}.items():
            with self.subTest(message=message):
                repo.git("switch", "-q", "-C", "case", "master")
                repo.commit(message)
                code, out, err = repo.run("next", "master", "case")
                self.assertEqual((code, out), (0, version + "\n"))
        repo.git("switch", "-q", "-C", "case", "master")
        repo.commit("feat!: rename the flags")
        self.assertIn("minor: a breaking change while the version is 0.y.z", repo.run("next", "master", "case")[2])

    def test_next_of_the_first_release_and_of_a_bump(self):
        repo = self.repo(tag=None)
        repo.commit("feat: add the api")
        self.assertEqual(repo.run("next", "master", "develop"), (0, "0.1.0\n", "stn-release: last release none; the first release\n"))
        self.assertEqual(repo.run("next", "master", "develop", "--initial", "1.0.0")[:2], (0, "1.0.0\n"))
        code, out, err = repo.run("next", "master", "develop", "--bump", "patch")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("no vX.Y.Z tag is merged into master: there is no release to bump", err)

        repo = self.repo()
        code, out, err = repo.run("next", "master", "develop")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("nothing to release: master..develop has no change", err)
        self.assertEqual(repo.run("next", "master", "develop", "--bump", "patch"), (0, "1.2.4\n", "stn-release: last release v1.2.3; patch, as asked\n"))
        self.assertEqual(repo.run("next", "master", "develop", "--bump", "minor")[:2], (0, "1.3.0\n"))
        self.assertEqual(repo.run("next", "master", "nowhere")[0], 2)
        self.assertEqual(repo.run("next", "master", "develop", "--initial", "1.0")[0], 2)

    def test_changes_leave_out_back_merges_released_patches_and_reverts(self):
        repo = self.repo()
        repo.git("switch", "-q", "-c", "hotfix/cart-total", "master")
        repo.commit("fix(cart): round the total")
        repo.git("switch", "-q", "master")
        repo.merge("hotfix/cart-total", "Merge pull request #50 from me/hotfix/cart-total", "fix(cart): round the total")
        repo.git("tag", "-a", "v1.2.4", "-m", "v1.2.4")
        expire = repo.commit("fix(auth): expire old tokens")
        repo.git("switch", "-q", "develop")
        repo.merge("hotfix/cart-total", "Merge pull request #51 from me/hotfix/cart-total", "chore: merge hotfix/cart-total into develop")
        repo.git("cherry-pick", expire)
        picked = repo.short("HEAD")
        fuzzy = repo.short(repo.commit("feat(search): fuzzy search"))
        repo.git("revert", "--no-edit", "HEAD")
        revert = repo.short("HEAD")
        tags = repo.short(repo.commit("feat(todos): tag the todos"))
        self.assertEqual(
            repo.run("changes", "master", "develop")[:2],
            (
                0,
                "Changes in master..develop: 4 changes in 4 commits.\n"
                "Last release: v1.2.4. Next version: 1.3.0 (minor: a feat).\n"
                "\n"
                "Added\n"
                "- feat(todos): tag the todos\n"
                f"  commit {tags}\n"
                "\n"
                "Reverted: reverted within the range: left out\n"
                "- feat(search): fuzzy search\n"
                f"  commit {fuzzy}\n"
                '- Revert "feat(search): fuzzy search"\n'
                f"  commit {revert}\n"
                "\n"
                "Released: already on master as the same patch: left out\n"
                "- fix(auth): expire old tokens\n"
                f"  commit {picked}\n",
            ),
        )

    def test_changes_of_other_merges_and_of_a_revert_of_a_release(self):
        repo = self.repo()
        repo.git("switch", "-q", "master")
        old = repo.commit("feat: export to csv")
        repo.git("tag", "-a", "v1.3.0", "-m", "v1.3.0")
        repo.git("switch", "-q", "develop")
        repo.git("merge", "-q", "master")
        repo.git("switch", "-q", "-c", "feature/008-search")
        fix = repo.commit("fix: trim the query")
        feat = repo.commit("feat: search the todos")
        repo.git("switch", "-q", "develop")
        repo.merge("feature/008-search", "Merge pull request #60 from me/feature/008-search", "Search")
        repo.git("switch", "-q", "-c", "feature/009-labels")
        label = repo.commit("wip")
        repo.git("switch", "-q", "develop")
        repo.merge("feature/009-labels", "Merge branch 'feature/009-labels' into 'develop'", "feat(labels): label the todos", "See merge request me/app!12")
        repo.git("revert", "--no-edit", old)
        revert = repo.short("HEAD")
        _, out, _ = repo.run("changes", "master", "develop")
        self.assertIn(
            "Added\n"
            "- Search [feat, from its commits]\n"
            f"  pull request #60, branch feature/008-search; commits {repo.short(fix)} {repo.short(feat)}\n"
            "- feat(labels): label the todos\n"
            f"  pull request !12, branch feature/009-labels; commit {repo.short(label)}\n",
            out,
        )
        self.assertIn(
            'Unclassified: not Conventional Commits, or of no known type: decide each one\n- Revert "feat: export to csv"\n'
            f"  commit {revert}; reverts {repo.short(old)}, from an earlier release\n",
            out,
        )

    def test_changelog_creates_inserts_and_replaces_sections(self):
        repo = self.repo()
        repo.git("remote", "add", "origin", "git@github.com:me/app.git")
        body = repo.write("body.md", "### Added\n- Sessions refresh themselves (#42).\n\n\n### Fixed\n\n- A long title gets 422 (#45).\n")
        self.assertEqual(repo.run("changelog", "1.3.0", body, "--date", "2026-12-24"), (0, "CHANGELOG.md: added 1.3.0\n", ""))
        self.assertEqual(
            repo.read(),
            PREAMBLE + "\n## [1.3.0] - 2026-12-24\n\n### Added\n\n- Sessions refresh themselves (#42).\n\n"
            "### Fixed\n\n- A long title gets 422 (#45).\n\n"
            "[1.3.0]: https://github.com/me/app/releases/tag/v1.3.0\n",
        )
        repo.write("body.md", "### Changed\n\n- Search is faster.\n")
        self.assertEqual(repo.run("changelog", "1.4.0", body, "--date", "2026-12-30")[:2], (0, "CHANGELOG.md: added 1.4.0\n"))
        repo.write("body.md", "### Security\n\n- Tokens expire.\n")
        self.assertEqual(repo.run("changelog", "1.3.1", body, "--date", "2026-12-27")[:2], (0, "CHANGELOG.md: added 1.3.1\n"))
        repo.write("body.md", "### Changed\n\n- Search is faster and fuzzy.\n")
        self.assertEqual(repo.run("changelog", "1.4.0", body, "--date", "2026-12-31")[:2], (0, "CHANGELOG.md: replaced 1.4.0\n"))
        self.assertEqual(
            repo.read(),
            PREAMBLE + "\n## [1.4.0] - 2026-12-31\n\n### Changed\n\n- Search is faster and fuzzy.\n\n"
            "## [1.3.1] - 2026-12-27\n\n### Security\n\n- Tokens expire.\n\n"
            "## [1.3.0] - 2026-12-24\n\n### Added\n\n- Sessions refresh themselves (#42).\n\n"
            "### Fixed\n\n- A long title gets 422 (#45).\n\n"
            "[1.4.0]: https://github.com/me/app/compare/v1.3.1...v1.4.0\n"
            "[1.3.1]: https://github.com/me/app/compare/v1.3.0...v1.3.1\n"
            "[1.3.0]: https://github.com/me/app/releases/tag/v1.3.0\n",
        )

    def test_changelog_keeps_the_unreleased_section_and_the_style_of_the_file(self):
        repo = self.repo()
        repo.git("remote", "add", "origin", "https://gitlab.com/group/app.git")
        repo.write(
            "CHANGELOG.md",
            "# Changelog\n\n## [Unreleased]\n\n## [1.0.0] - 2026-01-31\n\n### Added\n\n- The api.\n\n"
            "[unreleased]: https://gitlab.com/group/app/-/compare/v1.0.0...HEAD\n"
            "[1.0.0]: https://gitlab.com/group/app/-/tags/v1.0.0\n",
        )
        body = repo.write("body.md", "### Fixed\n\n- Dates parse.\n")
        self.assertEqual(repo.run("changelog", "1.0.1", body, "--date", "2026-02-02")[:2], (0, "CHANGELOG.md: added 1.0.1\n"))
        self.assertEqual(
            repo.read(),
            "# Changelog\n\n## [Unreleased]\n\n## [1.0.1] - 2026-02-02\n\n### Fixed\n\n- Dates parse.\n\n"
            "## [1.0.0] - 2026-01-31\n\n### Added\n\n- The api.\n\n"
            "[unreleased]: https://gitlab.com/group/app/-/compare/v1.0.1...HEAD\n"
            "[1.0.1]: https://gitlab.com/group/app/-/compare/v1.0.0...v1.0.1\n"
            "[1.0.0]: https://gitlab.com/group/app/-/tags/v1.0.0\n",
        )
        plain = "# Changelog\n\n## [1.0.0] - 2026-01-31\n\n### Added\n\n- The api.\n"
        repo.write("CHANGELOG.md", plain)
        self.assertEqual(repo.run("changelog", "1.0.1", body, "--date", "2026-02-02"), (0, "CHANGELOG.md: added 1.0.1\n", ""))
        self.assertNotIn("]: https://", repo.read())
        repo.git("remote", "set-url", "origin", os.path.join(self.folder, "origin.git"))
        os.remove(os.path.join(repo.path, "CHANGELOG.md"))
        self.assertEqual(
            repo.run("changelog", "1.0.1", body, "--date", "2026-02-02"),
            (0, "CHANGELOG.md: added 1.0.1\n", "stn-release: no link for 1.0.1: origin is not on GitHub or GitLab\n"),
        )

    def test_changelog_refuses_what_it_cannot_write(self):
        repo = self.repo()
        original = "# Changelog\n\n## [1.0.0] - 2026-01-31\n\n### Added\n\n- The api.\n"
        repo.write("CHANGELOG.md", original)
        bodies = {
            "### Notes\n\n- A note.\n": "the only headings are ### Added, ### Changed",
            "Some words.\n\n### Added\n\n- A thing.\n": "the body starts with a section heading",
            "### Added\n\n### Fixed\n\n- A fix.\n": "### Added has no entry",
            "### Fixed\n\n- A fix.\n\n### Added\n\n- A thing.\n": "put the sections in this order: Added, Changed",
            "### Added\n\n- A thing.\n\n### Added\n\n- Another.\n": "### Added appears twice",
            "": "no section, such as ### Added",
        }
        for text, message in bodies.items():
            with self.subTest(body=text):
                code, out, err = repo.run("changelog", "1.1.0", repo.write("body.md", text))
                self.assertEqual((code, out), (1, ""))
                self.assertIn(message, err)
        body = repo.write("body.md", "### Added\n\n- A thing.\n")
        for text, message in {
            "# Changelog\n\n## [Unreleased]\n\n### Added\n\n- Pending.\n": "[Unreleased] has entries",
            "# Changelog\n\n## 1.0.0 (2026-01-31)\n\n- The api.\n": "is not a Keep a Changelog heading",
        }.items():
            with self.subTest(changelog=text):
                repo.write("CHANGELOG.md", text)
                code, _, err = repo.run("changelog", "1.1.0", body)
                self.assertEqual(code, 1)
                self.assertIn(message, err)
                self.assertEqual(repo.read(), text)
        self.assertEqual(repo.run("changelog", "1.1", body)[0], 2)
        self.assertEqual(repo.run("changelog", "1.1.0", body, "--date", "24/12/2026")[0], 2)
        self.assertEqual(repo.run("changelog", "1.1.0", os.path.join(self.folder, "missing.md"))[0], 2)

    def test_merged_finds_the_commit_that_brought_a_branch_in(self):
        repo = self.repo()
        repo.git("switch", "-q", "-c", "release/1.3.0")
        repo.commit("chore(release): bump the version to 1.3.0")
        repo.git("switch", "-q", "master")
        merge = repo.merge("release/1.3.0", "Merge pull request #70 from me/release/1.3.0")
        repo.git("switch", "-q", "-c", "hotfix/late", "master")
        repo.commit("fix: a late fix")
        repo.git("switch", "-q", "master")
        repo.merge("hotfix/late", "Merge pull request #71 from me/hotfix/late")
        code, out, err = repo.run("merged", "release/1.3.0", "master")
        self.assertEqual((code, out), (0, merge + "\n"))
        self.assertIn(f"release/1.3.0 came into master with {repo.short(merge)} Merge pull request #70", err)

        repo.git("switch", "-q", "-c", "quick", "master")
        quick = repo.commit("fix: a quick fix")
        repo.git("switch", "-q", "master")
        repo.git("merge", "-q", "--ff-only", "quick")
        repo.commit("chore: after the quick fix")
        self.assertEqual(repo.run("merged", "quick")[:2], (0, quick + "\n"))

        repo.git("switch", "-q", "-c", "pending", "master")
        repo.commit("feat: not merged yet")
        code, out, err = repo.run("merged", "pending", "master")
        self.assertEqual((code, out), (1, ""))
        self.assertIn("pending is not merged into master", err)
        self.assertEqual(repo.run("merged", "nowhere", "master")[0], 2)


if __name__ == "__main__":
    unittest.main()
