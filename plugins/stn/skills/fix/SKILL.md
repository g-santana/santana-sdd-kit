---
name: fix
description: Fix a regular bug on a fix/<slug> branch from develop. It reopens the feature whose behavior the bug breaks, reproduces the bug with a failing test, fixes its root cause, records in the feature what was fixed, how and why, and passes the test, build and review gates.
argument-hint: <bug description>
disable-model-invocation: true
---

# Fix

Bug: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`, `${CLAUDE_PLUGIN_ROOT}/references/git-flow.md` and `${CLAUDE_PLUGIN_ROOT}/references/fixes.md`, which has the procedure.

## 1. Understand the bug

1. If no bug was described, ask for one and stop.
2. Restate it: what happens, what should happen instead, and how to reproduce it. When the report does not say enough to reproduce it, ask for what is missing, such as the input, the endpoint or the screen, the error and the version.
3. Find the feature it belongs to, as `fixes.md` says. A bug that is only on `master`, in a released version, and urgent, is a hotfix: offer `/stn:hotfix` instead.
4. **Already started**: when a `fix/*` branch with this feature reopened already exists, because an earlier run was interrupted, check it out, read the feature's fix entry and `progress.md`, and continue from the first step they do not show as done.

## 2. Branch and reopen

1. Run `git status --porcelain`. If tracked files have uncommitted changes, stop and ask the user what to do with them, so that they do not leak into the fix.
2. Run `git fetch origin`. `develop` must exist: if it does not, stop, because the project does not follow git flow yet.
3. The branch: `fix/<slug>`, where the slug describes what is fixed, in at most 40 characters with the prefix (`git-flow.md`), and is free locally and on the remote. Create it with `git switch --no-track -c fix/<slug> origin/develop`, or from `develop` when there is no remote.
4. Reopen the feature on the branch, or document the code first when no feature documents it (`fixes.md`).

## 3. Fix it

Follow the procedure of `fixes.md`: reproduce the bug with a failing test, find its root cause, record both in the feature's documents and its fix entry, then fix the cause and commit the test and the fix together.

## 4. Pass the gates

Invoke stn:test, stn:build and stn:review for the feature with the Skill tool, in this order: the gates of the reopened feature apply to the fix as to any other change. Each skill fixes what fails under its own rules and records its results in the feature's documents.

## 5. Report

The bug, its cause, the fix and why, the regression tests, the documents changed, and the results of the gates and of the review. Next step: `/stn:close`, which archives the feature again, pushes the branch and opens the pull request into `develop`.
