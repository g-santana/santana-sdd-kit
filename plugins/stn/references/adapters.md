# Language adapters

`stn` is language-agnostic. Everything that depends on a language, a framework or a toolchain is delegated to an **adapter**: a skill that provides one **capability** for one **stack**.

## Capabilities

| Capability | Used by | The adapter provides |
|---|---|---|
| `implement` | stn:plan, stn:implement | the idioms and conventions of the stack: project structure, error handling, structured logging, configuration, concurrency, framework usage, and how to write its tests |
| `test` | stn:test | the commands for unit, integration and end-to-end tests, for concurrency and race checks, and for the coverage of the whole project and of the changed files, honoring the declared exclusions |
| `build` | stn:build | the commands to build, lint and statically analyze, and how to start the application locally and smoke-test it |
| `review` | stn:inspect, for stn:review | stack-specific checklists for the code, performance and security reviews, and the dependency audit commands |

Adapters provide knowledge and commands. The core skill stays in charge of the workflow, the gates and the feature files.

## Stack profile

The `Stack` section of `PATTERNS.md` lists the components of the project:

```markdown
## Stack

| Component | Path | Pack | Languages and frameworks |
|---|---|---|---|
| api | services/api | stn-go | Go 1.26, Gin, PostgreSQL |
| web | web | stn-ts | TypeScript, React, Vite |
```

When the section is missing, detect the components from their manifest files, write the section and tell the user what you found:

| Manifest files | Pack |
|---|---|
| `go.mod` | `stn-go` |
| `pyproject.toml`, `Pipfile`, `requirements*.txt`, `setup.py` | `stn-python` |
| `build.gradle`, `build.gradle.kts`, `settings.gradle`, `settings.gradle.kts`, `pom.xml` | `stn-jvm` |
| `package.json`, `tsconfig.json` | `stn-ts` |

## Finding the adapter

For each component and capability, use the first adapter found:

1. **Mapped local skill**: the skill named for that capability and component in the `Skills` section of `PATTERNS.md`.
2. **Conventional local skill**: a project skill in `.claude/skills/` named `stn-<capability>-<component>` or `stn-<capability>`, for example `stn-test-api`.
3. **Language pack**: the skill `stn-<pack>:<capability>`, for example `stn-go:test`, when the pack is installed.
4. **No adapter**: use the toolchain's standard commands, count the tests with `stn-tests`, measure the coverage with `stn-coverage`, and tell the user which pack to install.

```markdown
## Skills

| Capability | Component | Skill |
|---|---|---|
| test | api | stn-test-api |
```

A local skill replaces the pack for its capability. To build on the pack instead, it says so, for example: "Apply `stn-go:test` first, then the rules below."

## Calling an adapter

Invoke it with the Skill tool, passing the component path and what the capability needs: the base branch and the changed files for `test` and `review`, the perspective for `review`, the endpoints to smoke-test for `build`. The adapter answers with:

- `implement`: the conventions to follow in the component.
- `test`: the commands run; the number of tests (total, new, passed, failed, skipped); the race check result; the coverage of the project and of the changed files; the exclusions applied; and, for each failure, the test and its cause.
- `build`: each check (build, lint, static analysis, start, each endpoint) with its command and its result.
- `review`: for each perspective, the items found, each one a `finding` or a `warning`, with `file:line`, the problem and the fix.

The numbers come from the `stn` plugin's own helpers, so that every stack reports them the same way: `stn-tests` counts the tests run, passed, failed and skipped from the runner's report, and `stn-coverage` measures the whole component and the changed files from the coverage tool's report, with the exclusions applied.

## Tools

An adapter runs the tools the project declares, at the versions it pins, through the project's own runner: Go `tool` directives, the project's virtual environment, the Gradle or Maven wrapper, the project's `node_modules`. A tool the project does not declare is used only when it is already installed on the machine. Never install a tool or add a dependency without the user's approval: report the check as not run, with the command that would add it.

## Language packs

| Pack | Stack |
|---|---|
| `stn-go` | Go 1.26+, Gin, Fiber |
| `stn-python` | Python 3, pipenv, FastAPI, Flask, Django, Gunicorn |
| `stn-jvm` | Java 25, Kotlin 2, Gradle, Maven, Spring Boot, Quarkus, Ktor |
| `stn-ts` | TypeScript 6 and 7, Node.js, npm, pnpm, Yarn, Bun, Express, NestJS, React, Vue, Svelte |

A pack provides one skill per capability, named after it (`skills/test/SKILL.md` becomes `stn-go:test`), with `user-invocable: false`: the core invokes these skills, users do not. Framework details live in the pack's `references/` folder, one file per framework with a section for each capability that needs them, read only when the component uses that framework. Every pack declares `stn` as a dependency.
