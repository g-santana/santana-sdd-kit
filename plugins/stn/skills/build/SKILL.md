---
name: build
description: Validate that the components a feature changes build, pass lint and static analysis, start locally and answer the smoke tests of the endpoints the feature adds or changes; for the remote layer, push and validate the CI pipeline and the infrastructure. Investigates and fixes what fails. Use when the user asks to build or validate a feature (buildar, validar o build), or as the stn:craft step that follows stn:test.
argument-hint: <feature id> [layer]
---

# Build

Feature and layer: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`. The gates are in `${CLAUDE_PLUGIN_ROOT}/references/layers-and-gates.md`.

## 1. Prepare

1. Find the feature with `${CLAUDE_PLUGIN_ROOT}/references/feature-lookup.md`, and check out its branch.
2. The layer: the one given, or else the current layer (`layers-and-gates.md`).
3. The base of the branch, which `stn-feature base` prints (`${CLAUDE_PLUGIN_ROOT}/references/git-flow.md`), the changed files (`git diff --name-only --diff-filter=d origin/<base>...HEAD`), and the components they belong to (the `Stack` section of `PATTERNS.md`).
4. The smoke checks: every endpoint the feature adds or changes, with its expected status and response, from the specs and from the `GATE:` checks of the tasks.
5. For each component, invoke its `build` adapter with the Skill tool, passing the component path, the layer and its smoke checks: the checks below run as it says. `${CLAUDE_PLUGIN_ROOT}/references/adapters.md` says how to find the adapter: for a component of the `stn-go` pack without a local skill, it is `stn-go:build`.

## 2. Layer 1: local

For each component, through its adapter:

1. **Build, lint and static analysis** pass with no errors, with the checks of the Build gate. Fix the code that fails. Never silence a check or relax its configuration to make it pass. When a configured check cannot run, stop and say how to fix the tool.
2. **Start the application locally**, with a local configuration: emulated services, and generated values for secrets, never real credentials. Keep its binaries and logs in a temporary directory outside the repository and, when its address is configurable, listen on `127.0.0.1` only, on a free port. Wait until it is ready, by its health endpoint or its port, with a timeout.
3. **Smoke test**: each endpoint answers `curl` on `localhost` as specified, both its status code and its response contract (headers, body, error format). Code without HTTP endpoints gets the equivalent local check: run the CLI, process a message, or call the library from a small program.
4. **Stop** every process you started, by its id, and remove the temporary files.

## 3. Layer 2: remote

1. **Push** the branch, setting its upstream on the first push.
2. **CI pipeline**: find it (`.github/workflows/`, `Jenkinsfile`, `.circleci/`, `.gitlab-ci.yml` or other) and follow its run on the pushed commit with the host's CLI, such as `gh run watch` or `gh pr checks --watch`. If it runs only for pull requests, open the pull request as a draft into the base (`git-flow.md`); stn:close marks it ready. Without the host's CLI, ask the user for the result, and record that the user reported it.
3. **When the pipeline fails**, read the logs of the failed jobs, find the cause, fix it, commit, push, and follow the new run.
4. **Infrastructure**: check that the connections to the services and resources the feature uses succeed, and run their validations, with the adapter's commands or the project's own. Stay read-only against real infrastructure: never apply changes (`terraform apply`, a deploy, creating or deleting cloud resources) without the user's explicit approval in this session.

## 4. After a fix

A fix that changes code makes the earlier test results stale: run stn:test for the layer again before this gate passes.

## 5. Record and report

1. Commit the fixes, following the commit rules of `git-flow.md`.
2. In `progress.md`, add the log entry of the layer's build gate: the commit, and each check with its command and result, including the URL of the pipeline run.
3. Report each check and its result, and what was fixed. Next step: when the feature has layer 2 tasks still to do, `/stn:implement <id>`; otherwise, `/stn:review <id>`.
