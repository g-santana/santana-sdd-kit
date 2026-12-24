# Releasing

How a version is chosen, written into the project, described in `CHANGELOG.md` and tagged. stn:release cuts releases from `develop` and tags them, stn:hotfix makes patch releases from `master`, and stn:changelog writes the release notes. The branches and pull requests are in `git-flow.md`.

## Versions

- [Semantic Versioning](https://semver.org/spec/v2.0.0.html): `MAJOR.MINOR.PATCH`, one version for the whole project.
- The next version follows from the changes the release carries, the commits in `origin/master..<branch>`: a breaking change bumps MAJOR (MINOR while the version is `0.y.z`), a `feat` bumps MINOR, and anything else bumps PATCH. A hotfix always bumps PATCH. The user can choose another version, as long as it is greater than the last one.
- The last version is the highest `vX.Y.Z` tag merged into `origin/master`. With no tag yet, the first release takes the version the version files hold, or `0.1.0` when they hold none or `0.0.0`.
- `stn-release next` computes it, `stn-release next --bump patch` gives the next patch, and `stn-release changes` lists what the release carries (see The helper).

## Version files

The `Release` section of `PATTERNS.md` lists the files that hold the project's version:

```markdown
## Release

| File | Version field |
|---|---|
| package.json | `version` |
| package-lock.json | `version`, `packages[""].version` |
```

When the section is missing, find the files, show them to the user, and write the section once the user confirms them:

| Stack | Files and fields |
|---|---|
| Node.js | `package.json` `version`; `package-lock.json` `version` and `packages[""].version` |
| Python | `pyproject.toml` `[project].version` or `[tool.poetry].version`; for a dynamic version, the attribute it reads, such as `__version__` |
| Gradle | `version` in `gradle.properties`, or in `build.gradle` or `build.gradle.kts` |
| Maven | the project's own `<version>` in `pom.xml`, the one directly under `<project>`, and the `<parent>` version of each module |
| Go | none: the tag is the version; a version variable set at build time with `-ldflags` reads it from the tag |
| Others | `Cargo.toml` `[package].version`, `Chart.yaml` `version` and `appVersion`, `.claude-plugin/plugin.json` `version`, a `VERSION` file |

To bump the version, change only those fields, never a dependency whose version happens to be the same. Then search the repository for the old version, and update the places that state the project's version, such as a Dockerfile label or the installation instructions. Commit it on its own: `chore(release): bump the version to X.Y.Z`.

## Changelog

`CHANGELOG.md`, at the project root, follows [Keep a Changelog 1.1.0](https://keepachangelog.com/en/1.1.0/):

```markdown
## [1.4.0] - 2026-12-24

### Added

- Sessions refresh themselves before they expire, without logging in again (#42).

### Fixed

- A todo title over 200 characters is refused with 422 instead of failing with 500 (#45).

[1.4.0]: https://github.com/<owner>/<repo>/compare/v1.3.2...v1.4.0
```

- One section per version, newest first, headed `## [X.Y.Z] - YYYY-MM-DD`. Its subsections, in this order and only those with entries: `Added`, `Changed`, `Deprecated`, `Removed`, `Fixed`, `Security`. Link references close the file.
- A version's section is written when its release or hotfix branch is cut, from what the branch carries. Features and fixes do not edit `CHANGELOG.md`, so their branches never conflict on it, and `[Unreleased]` stays empty.
- **Exactly the changes of the branch**: every change the users of the project can notice in `origin/master..<branch>` has an entry, and nothing else does.
- **Entries are for the users**: what they can do now, what behaves differently, and what they have to change. One sentence each, about the effect rather than the implementation, ending with the pull request (`(#42)`) or, without one, the feature id.
- **The subsection follows the effect**: a new capability is `Added`, a change of behavior `Changed`, something to be removed later `Deprecated`, something gone `Removed`, a bug fix `Fixed`, and the fix of a security weakness `Security`, whether its commit was a `fix` or a dependency upgrade: a vulnerability, a secret or personal data exposed in logs, responses or errors, or a missing authorization check.
- **Breaking changes** come first in their subsection, start with `**Breaking:**`, and say what users must change.
- **Left out**: what users cannot notice, such as tests, CI, refactoring, the project's feature documents, and the version bump and changelog commits of the release. Also left out: changes reverted within the release, and changes already released, such as a hotfix that came back into `develop`.

## Tags

- Annotated tags named `vX.Y.Z`, on the commit of `master` that merged the release or hotfix branch: `stn-release merged` finds it.
- Sign them when the repository signs commits or tags (`commit.gpgsign` or `tag.gpgSign`), with `git tag -s`, and never bypass signing: if signing fails, stop and tell the user.
- Never move or delete a tag that was pushed.

## The helper

`stn-release` is on the `PATH` while the plugin is enabled. It reads commit messages as Conventional Commits.

- `stn-release next [BASE] [HEAD] [--bump LEVEL] [--initial VERSION]` prints the next version, with the reason on standard error. BASE is `origin/master` and HEAD the current commit by default.
- `stn-release changes [BASE] [HEAD]` lists the changes of a release, one per pull request or commit, with their commits, grouped into the subsections they most likely belong to, and prints the next version. It also lists the changes that do not follow Conventional Commits, to be classified one by one, the internal ones, and those reverted within the range or already on BASE.
- `stn-release changelog VERSION BODY [--file FILE] [--date DATE]` writes BODY, a Markdown file of `###` subsections, as the section of VERSION: in version order, or in place of the section the version already has, with its link when `origin` is on GitHub or GitLab. It refuses a changelog that does not follow Keep a Changelog, and one with entries under `[Unreleased]`.
- `stn-release merged BRANCH [INTO]` prints the commit of INTO, `origin/master` by default, that brought BRANCH in.

Exit status: 0 on success, 1 when there is nothing to release, the branch is not merged, or the body or the changelog cannot be used, 2 when the command line or a revision is wrong.
