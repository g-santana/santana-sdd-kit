---
name: hotfix
description: Fix an urgent bug of the released version on a hotfix/<slug> branch from master. It bumps the patch version, reopens the feature whose behavior the bug breaks, reproduces the bug with a failing test, fixes its root cause with the smallest change, records in the feature what was fixed, how and why, and passes the test, build and review gates.
argument-hint: <bug description>
disable-model-invocation: true
---

# Hotfix

Bug: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`, `${CLAUDE_PLUGIN_ROOT}/references/git-flow.md`, `${CLAUDE_PLUGIN_ROOT}/references/releasing.md` and `${CLAUDE_PLUGIN_ROOT}/references/fixes.md`, which has the procedure.

A hotfix goes to `master` without waiting for a release, so it carries only the fix: the smallest change that removes the cause, with no refactoring and nothing unrelated. Urgency changes the scope, never the gates.

## 1. Understand the bug

1. If no bug was described, ask for one and stop.
2. Restate it: what happens, what should happen instead, and how to reproduce it. When the report does not say enough to reproduce it, ask for what is missing.
3. Check that the released version has it: the code at fault is on `origin/master`. A bug only on `develop` is a regular fix: offer `/stn:fix` instead.
4. Find the feature it belongs to, as `fixes.md` says.
5. **Already started**: when a `hotfix/*` branch with this feature reopened already exists, because an earlier run was interrupted, check it out, read the feature's fix entry and `progress.md`, and continue from the first step they do not show as done.

## 2. Branch, bump and reopen

1. Run `git status --porcelain`. If tracked files have uncommitted changes, stop and ask the user what to do with them.
2. Run `git fetch origin --tags`. `master` must exist.
3. The version: `stn-release next origin/master origin/master --bump patch`. It needs a `vX.Y.Z` tag on `master`: without one, nothing was released, so there is nothing to hotfix.
4. The branch: `hotfix/<slug>`, where the slug describes what is fixed, in at most 40 characters with the prefix (`git-flow.md`), and is free locally and on the remote. Create it with `git switch --no-track -c hotfix/<slug> origin/master`.
5. Bump the version files to the new version (`releasing.md`), and commit: `chore(release): bump the version to X.Y.Z`.
6. Reopen the feature on the branch, or document the code first when no feature documents it (`fixes.md`). The fix entry's heading carries the version.

## 3. Fix it

Follow the procedure of `fixes.md`: reproduce the bug with a failing test, find its root cause, record both in the feature's documents and its fix entry, then fix the cause and commit the test and the fix together.

## 4. Pass the gates

Invoke stn:test, stn:build and stn:review for the feature with the Skill tool, in this order, as for any other change. Each skill fixes what fails under its own rules. When a gate fails for a reason that predates the hotfix, explain it and let the user decide.

## 5. Report

The version, the bug, its cause, the fix and why, the regression tests, the documents changed, and the results of the gates and of the review. Next steps:

1. `/stn:close`: it writes the changelog section of the version, archives the feature again, pushes the branch and opens the pull request into `master`.
2. Once the pull request is merged with a merge commit, `/stn:release finish`: it tags the version on `master` and opens the back-merge into `develop`, or into the open release branch.
