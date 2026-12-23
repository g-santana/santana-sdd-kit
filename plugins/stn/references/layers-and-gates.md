# Layers and gates

Every task in `tasks.json` belongs to a layer. Layers are execution and validation phases, run in order: a layer starts only when every task of the layer before it is completed and that layer's gates pass.

A gate result holds for the commit it was run on, which its entry in `progress.md` records. A later change to any file outside `features/wip/<id>/` makes it stale: run the gate again before relying on it.

## Layer 1: local

All the code and tests that run on the developer's machine.

Gates:

- **Build**: the project builds, with no lint or static analysis errors. The checks are the ones the project configures (its build files, linter configuration, `PATTERNS.md` or CI pipeline), or else the `build` adapter's. A configured check that cannot run, such as a missing tool or one too old for the project, fails the gate; any other is reported as not run.
- **Tests**: every unit, integration and end-to-end test passes, concurrency tests included (with the race detector, or the stack's equivalent).
- **Coverage**: at least 90% on the changed files and at least 90% on the whole project (see Coverage below).
- **Smoke**: the application starts locally, and every endpoint the feature adds or changes answers `curl` on `localhost` as specified: status code and response contract. Code without HTTP endpoints (a CLI, a worker, a library) gets the equivalent local check.

## Layer 2: remote

Tasks that depend on infrastructure services, emulated (LocalStack, MiniStack) or real (GitHub, AWS and others). Only features that need such services have layer 2 tasks.

Gates:

- **CI pipeline**: the pipeline (GitHub Actions, Jenkins, CircleCI or other) passes on the pushed branch. If the pipeline only runs for pull requests, open the pull request as a draft; stn:close marks it ready for review.
- **Infrastructure**: the connections to the services and resources the feature uses succeed, and so do their validations.

## Layer 3: quality

Exactly three tasks: **Code review**, **Performance review** and **Security review**, run by stn:review.

Gate: **zero findings**. Warnings are acceptable and are recorded.

- A **finding** is anything that must change before the feature closes: a bug, a vulnerability, a performance defect, a broken project rule, missing error handling, a sensitive value in a log, and so on. When in doubt, it is a finding.
- A **warning** is an improvement that can wait. It is recorded in the feature README and does not block.

Fixing a finding changes code: run the layer 1 gates again, and the layer 2 gates if the feature has layer 2 tasks, before repeating the review that raised it.

## Steps per layer

stn:craft runs implement, test and build for each layer that has tasks, then the review:

| | implement | test | build |
|---|---|---|---|
| Layer 1 | the layer 1 tasks | unit, integration, end-to-end and concurrency tests; coverage | build, lint, static analysis; start the application and curl its endpoints |
| Layer 2 | the layer 2 tasks | tests against the infrastructure services | push; CI pipeline; infrastructure checks |
| Layer 3 | | | stn:review runs the three review tasks |

Unless the user or stn:craft names the layer, stn:implement works on the lowest layer that has unfinished tasks. stn:test and stn:build validate layer 2 when it has tasks and they are all completed, and layer 1 otherwise.

## Coverage

- **Thresholds**: at least 90% on the changed files and at least 90% on the whole project. Both must pass.
- **Per component**: when the project has several components (the `Stack` section of `PATTERNS.md`), both thresholds apply to each component the feature changes, as its `test` adapter measures it. The whole project of a component is the whole component. Components the feature does not change are not measured.
- **Changed files**: the source files added or modified on the branch compared with its base (`git diff --name-only --diff-filter=d origin/<base>...HEAD`), leaving out test files and exclusions. The changed files of a component are measured as one set.
- **Measure**: statements in Go and lines in the other stacks, as the stack's coverage tool records them. `stn-coverage` reads the tool's reports, applies the exclusions and checks both thresholds.
- **Exclusions**: code that cannot be tested meaningfully, or whose tests add little or no value because it holds no business rules: generated code, plain data structures (DTOs, entities without behavior), bootstrap and dependency wiring, thin infrastructure glue. Declare each exclusion, with its reason, in the coverage tool's configuration and in the `Coverage exclusions` section of `PATTERNS.md`. Code with business rules is never excluded.
- **Below a threshold**, the gate fails: write meaningful tests, ones that assert behavior, until both thresholds pass.
- **Concurrency**: code that runs concurrently (goroutines, threads, coroutines, async tasks, shared caches, connection pools) has tests that exercise it concurrently, run with the stack's race detection when there is one.
