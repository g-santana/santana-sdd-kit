---
name: close
description: Close a finished feature, fix or hotfix. It checks that every task and gate passed, brings the feature's documents up to date, moves features/wip/<id>/ back to features/<id>/, pushes the branch and opens the pull request into develop (feature/*, fix/*) or master (hotfix/*). Use when the user asks to close, finish or deliver a feature or a fix, or to open its pull request (fechar, encerrar, entregar, abrir o PR), or as the last stn:craft step.
argument-hint: [feature id]
---

# Close

Feature: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`, `${CLAUDE_PLUGIN_ROOT}/references/project-layout.md` and `${CLAUDE_PLUGIN_ROOT}/references/git-flow.md`.

## 1. Check that it is finished

1. Find the feature with `${CLAUDE_PLUGIN_ROOT}/references/feature-lookup.md`, and check out its branch: `feature/<id>`, or the `fix/*` or `hotfix/*` branch that reopened it (`${CLAUDE_PLUGIN_ROOT}/references/fixes.md`). Its base is what `stn-feature base` prints.
   - **Already archived**: an earlier run was interrupted after it archived the feature. The branch then has `features/<id>/` and the close commit, and no `features/wip/<id>/`. Skip the rest of this section and section 2, except the changelog of step 5 on a `hotfix/*` branch when `CHANGELOG.md` has no section for its version yet, and go on with section 3.
2. Check every item below. When one fails, say what is missing and which step does it, and stop: only finished work is closed.
   - Tracked files have no uncommitted changes.
   - `stn-tasks check features/wip/<id>/tasks.json` passes, and every task is completed, the three reviews included.
   - In `progress.md`, the latest test and build gate entries of each layer the feature has passed, and none is stale: `git diff --name-only <recorded commit> HEAD` lists only files in `features/wip/<id>/` (`${CLAUDE_PLUGIN_ROOT}/references/layers-and-gates.md`).
   - The "Review" section of `README.md` records zero findings for each perspective.
   - On a `fix/*` or `hotfix/*` branch, the fix has its entry under "Fixes" in `README.md`, with every field filled in.
   - On a `hotfix/*` branch, the version is still the next patch of `master`: `stn-release next origin/master HEAD --bump patch` prints the version the hotfix bumped to. When `master` has a newer tag, stop and ask: the hotfix needs the changes of `master` and a new version.

## 2. Finish the documents

1. Make `README.md` true to what was built, checking it against the code and the gate entries: the summary, before and after, the affected files (`git diff --stat origin/<base>...HEAD`), the metrics, the key design decisions, the test coverage of the latest test gate, and the review warnings. Set its status line to `done`, with the date.
2. In `progress.md`, the count of completed tasks.
3. Archive the feature: `git mv features/wip/<id> features/<id>`. Update the links that point into `features/wip/<id>/` from other documents of the project.
4. Commit, following `git-flow.md`: `docs(<id>): close the feature`, or `docs(<id>): close <branch>` on a fix or hotfix branch. These commits change only feature documents, so the gates stay valid.
5. On a `hotfix/*` branch, invoke stn:changelog with the Skill tool: it writes and commits the section of the patch version.

## 3. Push and open the pull request

Push the branch and open its pull request into the base as `git-flow.md` says (Opening a pull request), or update the one the branch already has, such as the draft stn:build opens for a layer 2 pipeline:

- The title, in Conventional Commits style and at most 72 characters: `feat(<scope>): <what the feature delivers>` for a feature, and `fix(<scope>): <what was fixed>` for a fix or a hotfix.
- The body, from `${CLAUDE_SKILL_DIR}/templates/pull-request.md`, filled in from `README.md`, `technical-spec.md`, `tasks.json`, `progress.md` and, for a fix, its entry under "Fixes".

Never merge the pull request: merging is the user's decision.

## 4. Clean up and report

1. Delete the stn:craft state of the feature, `.stn/state/<id>.md`, when it exists: the feature is closed.
2. Report the pull request, or that it was printed, the branch and its base, and the archived folder. Next step: the review and merge of the pull request. On a hotfix branch, once it is merged with a merge commit, `/stn:release finish` tags the version and opens the back-merge.
