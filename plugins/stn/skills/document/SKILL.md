---
name: document
description: Document an existing feature of the project that has no documentation yet, from its code. It writes the five documents of a feature folder in features/<slug>/, with no number, on a chore branch, and opens its pull request. Run it only when the user asks.
argument-hint: <feature name or description>
disable-model-invocation: true
---

# Document

Feature: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`, `${CLAUDE_PLUGIN_ROOT}/references/documenting.md` and `${CLAUDE_PLUGIN_ROOT}/references/git-flow.md`.

## 1. Check that it has no documents

1. Look for the feature as `${CLAUDE_PLUGIN_ROOT}/references/feature-lookup.md` says.
   - **A feature folder documents it**: stop, name the folder, and offer `/stn:revisit <feature>`. Bringing documents up to date is a change to that feature, for stn:craft or stn:fix.
   - **A feature folder documents part of it**: document only the rest, and say so.
   - **No code does it**: stop and say so, and offer stn:discuss to define it.
2. Find its code and its scope as `documenting.md` says (Scope). When you ask the user about the scope, wait for the answer.
3. Name it with a slug, as `${CLAUDE_PLUGIN_ROOT}/references/project-layout.md` says (Names). `features/<slug>/` must not exist, in the working tree or on `origin/develop`.

## 2. Branch

1. Run `git status --porcelain`. If tracked files have uncommitted changes, stop and ask the user what to do with them, so that they do not leak into the branch.
2. Create `chore/docs-<slug>` from `origin/develop`, as `git-flow.md` says (Branch names), or from `develop` without a remote. Several features go on one branch, `chore/docs-<topic>`.

## 3. Write the documents

Write the five documents in `features/<slug>/` as `documenting.md` says, for the code of this branch, which is the code of `develop`. The status line of the README is `documented, YYYY-MM-DD`. Commit them: `docs(<slug>): document the existing feature`, one commit for each feature.

## 4. Open the pull request

Push the branch and open its pull request into `develop` as `git-flow.md` says (Opening a pull request):

- The title: `docs(<slug>): document the existing feature`, or `docs: document <what>` for several features.
- The body: what the feature does, in two or three sentences; a link to its README; the code it covers, by component; the open questions; the warnings noticed while documenting; and that no code changed.

## 5. Report

Report the folder, the branch and the pull request. When it could not be opened, the report holds its title, its address and its whole body, in a fenced code block (`git-flow.md`, Opening a pull request). List the open questions for the user to answer, and the warnings, each with `path:line`, offering stn:fix for the ones that are bugs. When the user answers a question, put the answer in the documents, then commit and push it: `docs(<slug>): <what was settled>`.

Next step: the review and merge of the pull request, by someone who knows the feature. The documents record what the code does, and what its intent was inferred to be.
