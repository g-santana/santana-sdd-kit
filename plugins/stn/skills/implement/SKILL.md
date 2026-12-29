---
name: implement
description: Implement the planned tasks of a feature, one layer at a time, following the conventions of each component's stack, and keep the feature's tasks.json, progress.md and README.md true to the code as it lands. Use when the user asks to implement or develop a planned feature (implementar, desenvolver), or as the stn:craft step that follows stn:plan.
argument-hint: <feature id> [layer]
---

# Implement

Feature and layer: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md` and `${CLAUDE_PLUGIN_ROOT}/references/git-flow.md`. The tasks follow `${CLAUDE_PLUGIN_ROOT}/references/tasks-json.md`, and the layers `${CLAUDE_PLUGIN_ROOT}/references/layers-and-gates.md`.

## 1. Prepare

1. Find the feature with `${CLAUDE_PLUGIN_ROOT}/references/feature-lookup.md`. It must be in `features/wip/<id>/` with a `tasks.json`: if it was not planned yet, stop and point to stn:plan. Check out its branch when another one is checked out. Stop and ask if tracked files have uncommitted changes that are not part of this feature.
2. The layer: the one given, or else the current layer (`layers-and-gates.md`). `stn-tasks next features/wip/<id>/tasks.json` shows it and its ready tasks. Layer 3 belongs to stn:review: when only review tasks remain, say so and point to the next step.
3. Read the specs, `tasks.json`, `progress.md`, `README.md` and `PATTERNS.md`, and the code that the tasks of the layer touch.
4. For each component those tasks touch, invoke its `implement` adapter with the Skill tool, passing the component path, and follow the conventions it gives. Project rules win over them. `${CLAUDE_PLUGIN_ROOT}/references/adapters.md` says how to find the adapter: for a component of the `stn-go` pack without a local skill, it is `stn-go:implement`.
5. Set the status line of `README.md` to `in progress`.

## 2. Work through the tasks

Take the ready tasks one at a time, in the order `stn-tasks next` lists them, and run it again after each one. For each task:

1. Run `stn-tasks status features/wip/<id>/tasks.json <task> "in progress"`.
2. Write the code and its tests in the files the task lists, as its description says, following the technical spec and the component's conventions. The tests come with the code: unit tests for the logic, integration or end-to-end tests where the task crosses a boundary, and concurrency tests for code that runs concurrently.
3. Check every acceptance criterion of the task, and run every `GATE:` check. Fix what fails until it passes for real (`principles.md`).
4. Run `stn-tasks status features/wip/<id>/tasks.json <task> completed`.
5. In `progress.md`, check the task off, update the count, and add its log entry: the files changed, each gate with its command and result, and what was learned.

Commit as you go, following the commit rules of `git-flow.md`. Each time a unit of code works, that is, it builds and its tests pass, commit it before you move on, together with the feature documents that describe it. A unit is something like a parser with its tests, a middleware with its tests, or the wiring that puts them to use. Units are not tasks: a task can take several commits, and two tasks can share one. A feature made of several units never lands in a single commit. Push the branch after meaningful progress, setting its upstream on the first push. Without a remote, say so and go on.

## 3. When the plan does not fit

The code is the truth, and the documents follow it:

- **A detail is wrong or missing**, such as a file, an assumption about the current code or a step nobody foresaw: adjust and go on. Update the task's `files`, or add a task with the next id, run `stn-tasks sync` and `stn-tasks check` with the specs, and record the change under "Learned".
- **A design decision changes**: update the technical spec, with a new `DD-n` or the old one marked as superseded, and the reason.
- **The behavior or the scope would change**, that is, the functional spec: stop and ask the user before implementing it.
- **A gate cannot pass**: stop, explain why and propose options.

## 4. Keep the README current

As the code lands, update `README.md`: what was implemented, before and after, the affected files and metrics, and the key design decisions. Write what the code does now, not what the plan intended.

## 5. Report

When every task of the layer is completed, report the tasks done, the commits made, what changed from the plan and why, and anything the user should know. Next step: `/stn:test <id>`.
