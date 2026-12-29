# tasks.json

The task breakdown of a feature, in `features/wip/<feature-id>/tasks.json`. stn:plan writes it, and the execution steps keep `status` and `stats` current. Layers and their gates are in `layers-and-gates.md`.

- Schema: `${CLAUDE_PLUGIN_ROOT}/schemas/tasks.schema.json`
- Complete example: `${CLAUDE_PLUGIN_ROOT}/schemas/tasks.example.json`

## Format

```jsonc
{
  "feature": "007-session-refresh",          // feature id: the folder name
  "stats": {
    "total": 7,                              // number of tasks
    "done": 2,                               // tasks with status "completed"
    "by_layer": { "1": 3, "2": 1, "3": 3 }   // number of tasks in each layer
  },
  "tasks": [
    {
      "id": "TASK-001",                      // sequential, never reused
      "title": "...",                        // what to do
      "description": "...",                  // how: details, constraints, pointers to the specs
      "status": "to do",                     // "to do" | "in progress" | "completed"
      "layer": 1,                            // 1 local | 2 remote | 3 quality
      "complexity": "medium",                // "low" | "medium" | "high"
      "depends_on": [],                      // task ids
      "files": ["internal/session/token.go"],  // paths from the project root
      "acceptance_criteria": ["AC-1: ...", "GATE: build passes"],
      "references": ["US-1", "AC-2"]         // spec ids
    }
    // ...
  ],
  "dependency_graph": {
    "by_layer": {
      "1": { "level_0": ["TASK-001"], "level_1": ["TASK-002", "TASK-003"] },
      "3": { "level_0": ["TASK-005", "TASK-006", "TASK-007"] }
    }
  }
}
```

## Rules

1. **Ids** are `TASK-NNN`, numbered in creation order from `TASK-001` without gaps. Tasks are listed in id order. An id is never renumbered or reused.
2. **Layer 3** has exactly three tasks, titled `Code review`, `Performance review` and `Security review`. They have no `depends_on` (they always run after layers 1 and 2), no `files`, and the criterion `GATE: zero findings (warnings allowed)`.
3. **Dependencies** point to existing tasks of the same layer or a lower one. No task depends on itself, and there are no cycles. Order between layers is implicit and needs no dependency.
4. **Files** are paths relative to the project root, with forward slashes. List every file the task creates, changes or deletes, tests included.
5. **Acceptance criteria**: `AC-n: ...` items, numbered from 1 within the task, state what must be true. `GATE: ...` items name a check that must pass, such as `GATE: build passes` or `GATE: curl localhost:8080/health answers 200`. Every task has at least one criterion.
6. **References** are ids defined in the feature's specs: `US-n` (user story), `AC-n` (acceptance criterion), `BR-n` (business rule) and `EC-n` (edge case) in `functional-spec.md`, and `DD-n` (design decision) in `technical-spec.md`.
7. **Status** moves from `to do` to `in progress` to `completed`. A task is `completed` only when every criterion holds and every gate passed, with the evidence in `progress.md`.
8. **Derived data**: `stats` and `dependency_graph` are computed from `tasks`. Recompute both with `stn-tasks sync` whenever a task is added or removed, or changes status, layer or dependencies.
   - `stats.total` is the number of tasks, `stats.done` the number of `completed` tasks, and `stats.by_layer` the number of tasks in each layer, with all three keys present.
   - `dependency_graph.by_layer` has one entry per layer that has tasks. A task is at level 0 when none of its dependencies is in its own layer; otherwise its level is one more than the highest level among its same-layer dependencies. Each task appears in exactly one level, and the ids in a level are sorted.
9. **Parallel work**: tasks at the same level of a layer do not depend on one another. They may run in parallel only when their `files` do not overlap.
10. **Reopened features**: keep the completed tasks as history, add the new tasks with the next ids, and set the three layer 3 tasks back to `to do`.

## The stn-tasks helper

`stn-tasks` is on the `PATH` while the plugin is enabled.

- `stn-tasks sync <file>` recomputes `stats` and `dependency_graph`, rewrites the file in a stable format, and validates it.
- `stn-tasks check <file> [--spec <spec> ...]` validates the file against the schema and the rules above. Given the specs, it also checks traceability. A reference that no spec defines is an error, and so is a `US-n` or `AC-n` that no task implements. A `BR-n`, `EC-n` or `DD-n` that no task references is a warning.
- `stn-tasks next <file>` lists the tasks that can be worked on now. These are the tasks of the lowest unfinished layer whose dependencies are completed, with the ones in progress first.
- `stn-tasks status <file> <task> "<status>"` sets the status of a task and updates the derived data. It refuses to start or complete a task before its dependencies and every task of the lower layers are completed. Change statuses with it rather than by editing the file.

Exit status: 0 when the file is valid, 1 when it has errors, 2 when it cannot be read.
