# Fixes

How stn:fix and stn:hotfix correct a bug. A fix lives in the feature whose behavior it corrects: it reopens that feature on the fix branch, records what was wrong, how it was fixed and why, and passes the same gates as any other change to the feature. stn:close then archives the feature again and opens the pull request.

## The feature of a fix

Find the feature with stn:classify, giving it the behavior the bug breaks, that is, what should happen:

- **existing**, with a feature folder (`features/<id>/`): reopen it.
- **existing**, in code that no feature documents: document that capability first, as a documented feature (below).
- **new**: the behavior was never built, so this is a missing feature rather than a bug. Stop, and suggest the feature workflow: stn:discuss, or stn:craft with the description.
- **ambiguous**: ask the user the question stn:classify gives.

One fix belongs to one feature: the one whose documented behavior the bug breaks, or, when several are affected, the one that owns the code at fault. Name the others in the fix entry.

A feature still in progress (`features/wip/<id>/` on its `feature/<id>` branch) has not been merged: a bug in it is part of that work. Fix it on the feature branch, as a task of the feature, instead of on a fix branch.

**Code without feature documents.** On the fix branch, create `features/wip/<slug>/`, a documented feature without a number (`project-layout.md`), with the five documents from `${CLAUDE_PLUGIN_ROOT}/skills/plan/templates/`. Limit them to the capability the bug is in, and describe what the code does today, checked in the code: its rules and edge cases in the functional spec, and its components and paths in the technical spec. In `tasks.json`, a first task, already completed, records the documentation and references every story and criterion of the spec. Commit the documents before the fix: `docs(<slug>): document the existing feature`.

## Reopening on a fix branch

1. Create the branch from its base, as `git-flow.md` says: `fix/<slug>` from `develop`, or `hotfix/<slug>` from `master`. The slug describes what is fixed, such as `fix/todo-title-length`.
2. Move the feature: `git mv features/<id> features/wip/<id>`.
3. Change its documents as for a reopened feature (`tasks-json.md`, rule 10), with what the fix needs:
   - **`functional-spec.md`**: when the spec was wrong or silent about the case, correct the rule, marking it as changed by `fix/<slug>`, or add the business rule or edge case with the next number. When the code did not follow a correct spec, the spec stays as it is.
   - **`technical-spec.md`**: the design decision the fix makes or changes, as a new `DD-n` or a superseded one.
   - **`tasks.json`**: one task per unit of the fix, with the next ids, in layer 1, or in layer 2 for infrastructure code, referencing the spec ids the fix restores or adds. Its criteria include `AC-n: a regression test fails without the fix and passes with it`. Set the three review tasks back to `to do`, then run `stn-tasks sync` and `stn-tasks check` with the specs.
   - **`progress.md`**: the new tasks, still to do.
   - **`README.md`**: the status line, `in progress on fix/<slug>`, and the fix entry.

## The fix entry

In the feature README, under `## Fixes`, after `## Review`, the newest fix first. A hotfix adds its version to the heading: `### hotfix/<slug> (YYYY-MM-DD, version X.Y.Z)`.

```markdown
## Fixes

### fix/<slug> (YYYY-MM-DD)

- **Bug**: <what went wrong, as reported, and how to reproduce it>.
- **Expected**: <the behavior the specs or the users expect, with its spec ids>. **Actual**: <what happened instead>.
- **Cause**: <the root cause, with `path:line`, and the commit that introduced it when known>.
- **Fix**: <what changed, and how>.
- **Why**: <why this fix: the alternatives set aside, and why>.
- **Unchanged**: <the behavior around the bug that must keep working, and the tests that guard it>.
- **Tests**: <the regression tests, which fail without the fix and pass with it>.
- **Documents**: <the spec ids added or corrected, or "none: the code did not follow the specs">.
- **Tasks**: <TASK-NNN>.
```

Write it as the work goes: the bug when the fix starts, the cause when it is found, the rest with the fix.

## The procedure

1. **Reproduce** the bug before changing any code. Write a test that fails because of it, at the lowest level that shows it: a unit test when the cause is local, an integration or end-to-end test when it crosses a boundary. Run it, and check that it fails for the reason the bug describes. If the bug cannot be reproduced, stop: report what was tried and ask for what is missing, such as the input, the environment or the version.
2. **Find the root cause**: follow the failing test to the code at fault, and know why it is wrong before choosing a fix. `git log -L <start>,<end>:<file>` and `git blame` find the commit that introduced it. Treating the symptom is not a fix: a retry around a failure, a null check where the value must never be null, or a catch-all that hides the error.
3. **Record** the bug and its cause in the feature's documents, as above, and set the fix task `in progress` with `stn-tasks status`.
4. **Fix** the cause with the smallest change that removes it, following the component's `implement` adapter (`adapters.md`). The regression test passes, and so do the component's other tests. Commit the test and the fix together, `fix(<scope>): <summary>`, with the documents that describe them (`git-flow.md`). Then complete the task with `stn-tasks status`, and add its entry to `progress.md`.
5. **Gates**: run stn:test, stn:build and stn:review with the Skill tool, for the feature, as for any other change: each one fixes what fails under its own rules. A gate failure that predates the fix, such as a coverage gap in code the fix did not touch, is the user's decision.
