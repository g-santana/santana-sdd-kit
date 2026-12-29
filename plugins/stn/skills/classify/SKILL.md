---
name: classify
description: Decide whether a feature is new or already exists in the project, by searching the feature documents, the directory tree and the code and reading the code of each candidate; reports a 0.00 to 1.00 confidence that the feature already exists. Use when the user asks whether a feature already exists (essa feature já existe?), or as the first step of stn:craft.
argument-hint: <refined feature, document or description>
context: fork
background: false
disallowed-tools: [Edit, Write, NotebookEdit]
---

# Classify

Feature: $ARGUMENTS

You are classifying this feature for a workflow that will either open a new feature or reopen an existing one. You do not see the conversation: what you know is the reference above and the project. Change nothing: this is a read-only investigation. Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`.

## 1. Understand the feature

Read what the reference points to: a refined folder (`docs/refined/<slug>/`, starting with `epic.md`), a discussion document, or a plain description. Write down its core capability in one sentence, and its key terms, as `${CLAUDE_PLUGIN_ROOT}/references/code-search.md` says.

A document marked `kind: change` names the feature it changes. Check that claim like any other evidence.

## 2. Search for candidates

Search the feature documents, the directory tree and the code for the core capability, as `code-search.md` says.

## 3. Confirm or discard

Read the code of each serious candidate, as `code-search.md` says, until you can say whether it implements the core capability fully, partly, or only shares names or entities with it. A name match is not a feature match.

## 4. Score

Score your confidence that the feature already exists, from 0.00 to 1.00, with two decimals:

| Score | Classification | When |
|---|---|---|
| 0.95 to 1.00 | existing | The code delivers the core capability, as confirmed by reading it; the request changes or extends it. |
| 0.56 to 0.94 | ambiguous | Part of the capability exists, or a feature covers the same domain with overlapping behavior, and the code does not settle whether this is an extension or a separate feature. |
| 0.00 to 0.55 | new | The capability is not implemented: the matches are only names, shared entities or neighboring features. |

Within a band, the score reflects how strong and how direct the evidence is.

## 5. Report

Return exactly this:

- **Classification**: `new`, `existing` or `ambiguous`.
- **Confidence**: the score.
- **Match**: for `existing` and `ambiguous`, the feature folder (`features/<id>/`) or, when the capability has no feature documents, the code that implements it; for `new`, the closest related features, if any.
- **Evidence**: the findings behind the score, each with `path:line`.
- **Question**, for `ambiguous` only: the question to ask the user. It names the candidate and the difference that decides the case, for example "Is this a change to 007-session-refresh, or a separate feature?"
