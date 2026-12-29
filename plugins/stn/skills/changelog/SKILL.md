---
name: changelog
description: Write the CHANGELOG.md section of a release or hotfix branch with exactly the changes it carries that master does not have yet, in the Keep a Changelog format, and commit it. Use when the user asks to write or update the changelog or the release notes (atualizar o changelog, notas da release), or when stn:release and stn:close prepare a version.
argument-hint: [release or hotfix branch]
---

# Changelog

Branch: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`. The format, the version rules and the `stn-release` helper are in `${CLAUDE_PLUGIN_ROOT}/references/releasing.md`.

## 1. The branch and its version

1. The branch: the one given, or else the current one. It must be a `release/X.Y.Z` or a `hotfix/<slug>` branch, since a changelog section describes what one release carries. On any other branch, ask which release to describe, offering the open `release/*` branch when there is one.
2. Stop and ask if tracked files have uncommitted changes. Run `git fetch origin --tags` when the project has a remote, and check out the branch. The base is `origin/master`, or `master` without a remote.
3. The version: `X.Y.Z` from the name of a release branch. For a hotfix branch, `stn-release next origin/master <branch> --bump patch`.

## 2. Read the changes

1. Run `stn-release changes origin/master <branch>`. It lists the changes the branch carries, one per pull request or commit, grouped into the subsections they most likely belong to, and the changes to leave out.
2. Read each change until you know its effect for the users of the project: its commit messages and, for a feature or a fix, its documents. A merged pull request names its branch: the feature id is in a `feature/<id>` name, and the folder a fix changed is in `git show --stat` of its commits. The feature's `README.md` has what it delivers, and a fix has its entry under `Fixes` there.
3. Decide the subsection of every change by its effect, as `releasing.md` says: the helper guesses from the commit type, and its guess is only a start. A `feat` that removes something is `Removed`, a `fix` of a security weakness, such as a secret written to the logs, is `Security`, an `Internal` change that users notice gets an entry, and each `Unclassified` change goes where its effect puts it, or is left out.

## 3. Write the section

1. Write the body in a temporary file outside the repository: the `###` subsections in the order of `releasing.md`, and in each one, entries of one sentence for the users of the project, each ending with its pull request or feature id. Breaking changes come first, starting with `**Breaking:**`.
2. Check the body against the list, change by change: every change that users can notice has an entry, and every entry comes from a change of the list. A change that an earlier section of `CHANGELOG.md` already describes, such as a hotfix that came back into `develop`, is left out.
3. Run `stn-release changelog X.Y.Z <body file>`. It inserts the section in version order, or replaces the section the version already has, with its link.
   - When it refuses `CHANGELOG.md` because the file follows another format, edit the file by hand, in the format it already uses, and tell the user.
   - When it refuses because `[Unreleased]` has entries, move the entries this release carries into the body, remove them from `[Unreleased]`, and run it again.
4. Read the section in `CHANGELOG.md` as it was written.

## 4. Commit and report

1. Commit `CHANGELOG.md` alone, following `${CLAUDE_PLUGIN_ROOT}/references/git-flow.md`: `docs(changelog): add X.Y.Z`, or `docs(changelog): update X.Y.Z` when the version already had a section. When the branch is already on the remote, push it, so that its pull request shows the change.
2. Report the version, the entries of each subsection, and the changes left out, each with its reason (internal, reverted within the release, already released), so that the user can see that nothing was lost.
