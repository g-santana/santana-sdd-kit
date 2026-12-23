---
name: plan
description: Plan the implementation of an open feature by writing functional-spec.md, technical-spec.md, tasks.json, progress.md and README.md in features/wip/<id>/, from its refined items and the current code. Use when the user asks to plan a feature (planejar), or as the stn:craft step that follows stn:open.
argument-hint: <feature id>
---

# Plan

Feature: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`. The feature folder is `features/wip/<id>/`, and its files are described in `${CLAUDE_PLUGIN_ROOT}/references/project-layout.md`.

## 1. Gather the inputs

1. Find the feature with `${CLAUDE_PLUGIN_ROOT}/references/feature-lookup.md`. It must be open: `features/wip/<id>/` exists and its branch is checked out. If not, stop and point to stn:open.
2. Read the sources, in this order:
   - `docs/refined/<slug>/`: the epic and every item.
   - What `features/wip/<id>/` already holds: the README stn:open wrote, or every document of a reopened feature.
   - `docs/raw/<slug>.md`, when it exists on this machine.
   - Without a refined folder, the source recorded in the README (a document or the text of a description) is the input.
3. Read `PATTERNS.md`: the rules, the stack and the coverage exclusions.
4. Study the code the feature touches until you know where each change goes: the modules and how they are layered, the patterns in use, the entities, the tests, the configuration, the infrastructure code and the CI pipeline. For each component, invoke its `implement` adapter with the Skill tool for the conventions of its stack (`${CLAUDE_PLUGIN_ROOT}/references/adapters.md`; for a component of the `stn-go` pack, `stn-go:implement`).

## 2. Write the specs

**`functional-spec.md`**, from `${CLAUDE_SKILL_DIR}/templates/functional-spec.md`: problem, goal, scope in and out, success metrics, user stories, acceptance criteria, business rules, edge cases, dependencies on external conditions, risks and the intended user experience. Number the user stories (`US-n`), the acceptance criteria (`AC-n`, across the whole feature), the business rules (`BR-n`) and the edge cases (`EC-n`). Every refined item is covered by at least one user story; say which.

**`technical-spec.md`**, from `${CLAUDE_SKILL_DIR}/templates/technical-spec.md`: executive summary, architecture overview, affected infrastructure (new or existing), design decisions (`DD-n`, with the alternatives and why they lost), changes to the domain entities, component changes (where each strategic change goes in the code, with paths), the tests to write, the security and performance impact, and the metrics added, changed or removed.

State facts about the current system only after checking them in the code, and mark assumptions as such.

## 3. Break it into tasks

Write `tasks.json` following `${CLAUDE_PLUGIN_ROOT}/references/tasks-json.md` and the layers of `${CLAUDE_PLUGIN_ROOT}/references/layers-and-gates.md`:

- **Layer 1**: the code and tests that run locally. Each task is a cohesive piece of work that leaves the code working: a few files, its own tests included, and its gates.
- **Layer 2**: only the tasks that depend on infrastructure services, emulated or real, with the CI pipeline and infrastructure gates.
- **Layer 3**: the three review tasks, exactly as `tasks-json.md` describes them.
- `description` says how, precisely enough for someone who has not read the specs; `files` lists every file to create or change, tests included.
- `acceptance_criteria` are the task's own, checkable criteria, numbered from `AC-1` within each task, plus its `GATE:` checks. They are not the feature's acceptance criteria: the spec ids the task implements (`US-n`, `AC-n`, `BR-n`, `EC-n`, `DD-n`) go in `references`.
- A task's `GATE:` checks prove its own work: it builds, its tests pass, and what it adds works, such as a benchmark or a `curl` on an endpoint it adds. Leave the layer gates to stn:test and stn:build, which apply their own policies: no task repeats the coverage thresholds, lint and static analysis, or the CI pipeline.
- Every user story and every acceptance criterion is implemented by at least one task.

Then run:

```bash
stn-tasks sync features/wip/<id>/tasks.json
stn-tasks check features/wip/<id>/tasks.json --spec features/wip/<id>/functional-spec.md --spec features/wip/<id>/technical-spec.md
```

`sync` computes `stats` and `dependency_graph`; `check` validates the file and its traceability to the specs. Fix every error, and every warning you can, before going on.

## 4. Write the progress file and the README

- **`progress.md`**, from `${CLAUDE_SKILL_DIR}/templates/progress.md`: every task, still to do. The execution steps add the files changed, the gate evidence and what was learned.
- **`README.md`**, from `${CLAUDE_SKILL_DIR}/templates/README.md`, replacing the placeholder stn:open wrote: what the feature will deliver, before and after, the files and metrics it will affect, the key design decisions, and the test coverage, still to be measured. stn:implement, stn:test and stn:close keep it true to what was actually built.

## 5. Reopened features

When the feature was reopened, edit its documents instead of rewriting them: add the new stories, criteria, rules and decisions with the next numbers, mark what changes or no longer applies, and keep the history readable. In `tasks.json`, keep the completed tasks, add the new ones with the next ids, and set the three review tasks back to `to do`.

## 6. Commit and report

1. Commit the feature folder, the refined folder (`docs/refined/<slug>/`) and, for a reopened feature, the move to `features/wip/`, in one commit: `docs(<id>): plan the feature`. Follow `${CLAUDE_PLUGIN_ROOT}/references/git-flow.md`, signing included.
2. Report in a few lines: the user stories and acceptance criteria, the tasks per layer, the critical path through the dependency graph, the main risks and the assumptions made. Next step: `/stn:implement <id>`.
