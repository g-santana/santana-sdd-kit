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

Read what the reference points to: a refined folder (`docs/refined/<slug>/`, starting with `epic.md`), a discussion document, or a plain description. Write down its core capability in one sentence, and its key terms: domain nouns, actions, entities, endpoints, events, screens and commands. Translate Portuguese terms into English, since the code and the documents are in English, and add synonyms.

A document marked `kind: change` names the feature it changes. Check that claim like any other evidence.

## 2. Search for candidates

- **Feature documents**: run `stn-feature list` (`${CLAUDE_PLUGIN_ROOT}/references/feature-lookup.md`), then search the key terms in `features/` and `docs/refined/`.
- **Directory tree**: packages, modules, folders and files whose names match the key terms.
- **Code**: the key terms and their variants (camelCase, snake_case, kebab-case, plurals) in identifiers, routes and handlers, SQL and migrations, events and topics, configuration keys, CLI commands, UI routes and test names.

## 3. Confirm or discard

Read the code of each serious candidate until you can say whether it implements the core capability fully, partly, or only shares names or entities with it. A name match is not a feature match. Note `path:line` for each piece of evidence.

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
