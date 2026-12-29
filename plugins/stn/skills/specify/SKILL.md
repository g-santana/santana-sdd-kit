---
name: specify
description: Refine a well-defined feature, usually a docs/raw/<slug>.md discussion document, into an ordered set of work items, the way a team refines a backlog in Jira or on a Kanban board, and save them to docs/refined/<slug>/. Use when the user asks to refine, break down or specify a feature (refinar, quebrar em tarefas), or when stn:craft starts from a discussion document.
argument-hint: <path or slug of the feature document>
---

# Specify

Feature document: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`.

## 1. Read the feature

1. Find the document with `${CLAUDE_PLUGIN_ROOT}/references/feature-lookup.md`. It is usually `docs/raw/<slug>.md`, but any Markdown file that details a feature will do. The output folder takes the document's file name, without the extension.
2. If its `status` is `draft`, or it lacks a goal, a scope or business rules, tell the user what is missing and ask whether to refine it as it is or go back to stn:discuss.
3. If it changes an existing feature (`kind: change`), load that feature's documents the way stn:revisit does: the items describe the change, not the whole feature again.
4. Read the parts of the project the feature touches: `PATTERNS.md`, the code, and the documents of related features. The items must fit the system as it is.

## 2. Break it down

Write the work items the way a good team refines a backlog:

- **Vertical slices.** Each item delivers something that can be tested and shown on its own. Do not split by technical layer ("the database", "the API") unless a piece of work truly stands alone, such as a data migration or a piece of infrastructure.
- **INVEST.** Independent where possible, negotiable, valuable, estimable, small (a few days of work at most) and testable.
- **Types.** `story` for value a user or a client can see; `task` for technical work with no visible behavior of its own; `spike` for a time-boxed investigation of an unknown that blocks other items.
- **Acceptance criteria** in Given/When/Then form, specific enough to become tests, including the non-functional ones: performance, security, limits.
- **Order.** Number the items in the order they should be built: dependencies first, then the riskiest and most valuable. Mark the items that depend on infrastructure services, since they become layer 2 work (`${CLAUDE_PLUGIN_ROOT}/references/layers-and-gates.md`).
- **Complete, and nothing more.** Together, the items cover the whole scope of the document: every business rule, requirement and edge case lands in at least one item, and nothing out of scope gets in.
- **No review items.** Every feature gets a code, a performance and a security review in the quality layer.

A small feature can be a single item.

## 3. Write the folder

Write `docs/refined/<slug>/` (`${CLAUDE_PLUGIN_ROOT}/references/project-layout.md`):

- `epic.md`, from `${CLAUDE_SKILL_DIR}/templates/epic.md`: the feature as a whole. `docs/raw/` is not versioned, so the epic carries everything planning will need from the document: problem, goal, scope, business rules, requirements, edge cases, decisions and their reasons, approach, test strategy, risks, open questions and the table of items.
- One `NN-<item-slug>.md` per item, from `${CLAUDE_SKILL_DIR}/templates/item.md`, numbered from `01` in build order.

If the folder already exists, update it instead of starting over: keep the numbers of the items that remain, add new items after the last number, and delete the items that no longer apply.

Do not commit. The folder goes into the feature branch together with the plan (stn:open, stn:plan).

## 4. Report

In a few lines: the folder, the items (number, title, type, priority, complexity), the build order and why, and what the document left open that the items had to assume. Next step: `/stn:craft <slug>`.
