---
name: test
description: Run every test of the components a feature changes, unit, integration, end-to-end and concurrency, enforce at least 90% coverage on the changed files and on each whole component, investigate and fix failures, and record the results in the feature README. Use when the user asks to test a feature or check its coverage (testar, cobertura), or as the stn:craft step that follows stn:implement.
argument-hint: <feature id> [layer]
---

# Test

Feature and layer: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`. The gates and the coverage policy are in `${CLAUDE_PLUGIN_ROOT}/references/layers-and-gates.md`.

## 1. Prepare

1. Find the feature with `${CLAUDE_PLUGIN_ROOT}/references/feature-lookup.md`, and check out its branch.
2. The layer: the one given, or else the current layer (`layers-and-gates.md`). If tasks of that layer are not all completed, say that the results are provisional.
3. The base of the branch, which `stn-feature base` prints (`${CLAUDE_PLUGIN_ROOT}/references/git-flow.md`), and the changed files: `git diff --name-only --diff-filter=d origin/<base>...HEAD`.
4. The components those files belong to (the `Stack` section of `PATTERNS.md`), and the `Coverage exclusions` of `PATTERNS.md`.

## 2. Run the tests

For each component, invoke its `test` adapter with the Skill tool, passing the component path, the base, the changed files and the layer, and run the tests as it says. `${CLAUDE_PLUGIN_ROOT}/references/adapters.md` says how to find the adapter: for a component of the `stn-go` pack without a local skill, it is `stn-go:test`. The tests to run:

- **Layer 1**: the unit, integration, end-to-end and concurrency tests, with race detection where the stack has it, and the coverage of the changed files and of the whole component.
- **Layer 2**: the same, plus the tests against the infrastructure services the feature uses. Tests that create, change or delete real resources, anything but emulated or disposable ones, run only with the user's explicit approval in this session.

## 3. Fix the failures

Investigate each failure until you know its cause, then fix the side that is wrong:

- **The code is wrong** when the test asserts what the specs say (an AC, BR or EC) or what the code did before the feature: fix the code.
- **The test is wrong** when it asserts something the specs do not say, depends on timing, order or shared state, or checks an implementation detail that rightly changed: fix the test, and keep it as strict about behavior as it was.
- **A flaky test** gets its cause found, running it repeatedly if needed, and fixed. Never retry it until it passes, skip it or delete it.
- **A failure that predates the feature**, where neither the test nor the code it covers changed on the branch: confirm it on the base in a temporary worktree (`git worktree add`, removed afterwards), then ask the user whether to fix it here or in a separate fix branch.

Run the tests again after each fix.

## 4. Reach the coverage

Both thresholds must pass for every component: the changed files, measured as one set, and the whole component, each at 90% or more.

- **Below a threshold**, write tests for the uncovered code, starting with the business rules, the error paths and the edge cases (`EC-n`) of the specs. A test asserts behavior: one that only executes code to raise the number does not count.
- **Exclusions**: exclude code only when it fits the exclusion rules of `layers-and-gates.md`. Declare each new exclusion with its reason in the coverage tool's configuration and in the `Coverage exclusions` section of `PATTERNS.md`, and list it in the report.
- **A gap that predates the feature**: when the changed files pass and only the whole component fails, report the size of the gap and the least covered parts, and ask the user whether to close it here or in a separate fix branch. The gate stays failed until the coverage reaches the threshold.

Code of the feature that runs concurrently has tests that exercise it concurrently, run with race detection where the stack has it: write the missing ones.

## 5. Record

1. Commit the new and fixed tests, and any fix to the code, following the commit rules of `git-flow.md`.
2. In `progress.md`, add the log entry of the layer's test gate: the commit, and for each component the commands run and their results.
3. In `README.md`, fill in "Test coverage": for each component, the tests run, the new tests, the failed and skipped ones, the coverage of the changed files and of the whole component, and the race check; then the exclusions applied and the commit measured.

## 6. Report

For each component: the results, the failures found and how they were fixed, the tests added and the exclusions. When everything passes, the next step is `/stn:build <id>`. When a gate fails, say what fails, why, and the options.
