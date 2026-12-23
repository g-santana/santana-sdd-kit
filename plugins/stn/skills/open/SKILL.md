---
name: open
description: Open a new feature (features/wip/NNN-<slug>/, on a new feature/NNN-<slug> branch from develop) or reopen an existing one (features/<id>/ moved back to features/wip/<id>/). Use when the user asks to open or reopen a feature (abrir, reabrir), or as the stn:craft step that follows stn:classify.
argument-hint: <feature reference> [new | existing <feature id>]
---

# Open

Feature: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`, `${CLAUDE_PLUGIN_ROOT}/references/project-layout.md` and `${CLAUDE_PLUGIN_ROOT}/references/git-flow.md`.

## 1. New or existing

- When the arguments end with `new`, or with `existing` and a feature id (stn:craft passes what stn:classify decided), use that.
- When the reference is the folder or the id of a feature under `features/`, it is existing.
- Otherwise, run stn:classify, and ask the user when it comes back ambiguous.

When stn:classify found the capability in code that has no feature folder, open a new feature and record that code in its README (step 3).

## 2. Check the repository

1. Run `git status --porcelain`. If tracked files outside the feature's own `docs/refined/<slug>/` have uncommitted changes, stop and ask the user what to do with them, so they do not leak into the feature branch. The refined folder and untracked files come along to the new branch, as they should.
2. Run `git fetch origin` when the project has a remote. Without one, work from the local branches and say so.
3. `develop` must exist. If it does not, stop: the project does not follow git flow yet. Offer to create `develop` from `master`.

## 3. Open it

**Already open.** When `features/wip/<id>/` or its branch already exists, because an earlier run was interrupted or the feature is in progress, do not start over: switch to the branch, create what is missing, and report it as already open.

**New feature.**

1. The id: `stn-feature next-id` gives the number. The slug is the one of the refined folder or of the document, or follows from the description (`project-layout.md`).
2. The branch: `git switch --no-track -c feature/<id> origin/develop` (`develop` when there is no remote). Its name fits in 40 characters.
3. The folder: `features/wip/<id>/README.md`, from `${CLAUDE_SKILL_DIR}/templates/README.md`, with the title, the source and, when there is existing code without feature documents, its paths. When the source is a plain description, copy its full text: nothing else records it.

**Existing feature.**

1. The branch: `git switch --no-track -c feature/<id> origin/develop`. If that name is taken, add a short suffix that describes the change (`git-flow.md`).
2. The folder: `git mv features/<id> features/wip/<id>`.

Do not commit: stn:plan commits the feature documents together.

## 4. Report

One line each: the feature id, new or reopened, the branch and the folder. Next step: `/stn:plan <id>`.
