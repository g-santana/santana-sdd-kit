# santana-sdd-kit

A [Claude Code](https://code.claude.com) plugin marketplace for **Spec-Driven Development (SDD)**.

The `stn` plugin is a language-agnostic workflow that takes an idea from discussion to a reviewed pull request: specs, a task breakdown, quality gates, git flow and resumable state. Whatever depends on the stack (how to write, test, build and review Go, Python, Java/Kotlin or TypeScript code) comes from language packs and from each project's own skills.

> **Status: under construction.** The conventions are in place; the skills arrive in increments (see [Roadmap](#roadmap)).

## Install

In Claude Code:

```text
/plugin marketplace add g-santana/santana-sdd-kit
/plugin install stn@santana-sdd-kit
/plugin install stn-go@santana-sdd-kit       # the pack of each stack the project uses
/plugin install stn-python@santana-sdd-kit
/plugin install stn-jvm@santana-sdd-kit
/plugin install stn-ts@santana-sdd-kit
```

The skills are then available as `/stn:<skill>`, for example `/stn:discuss`. A language pack installs `stn` with it, and its skills are not invoked by hand: the workflow calls them.

To offer the kit to everyone who works on a project, commit this to the project's `.claude/settings.json`:

```json
{
  "extraKnownMarketplaces": {
    "santana-sdd-kit": {
      "source": { "source": "github", "repo": "g-santana/santana-sdd-kit" }
    }
  },
  "enabledPlugins": {
    "stn@santana-sdd-kit": true,
    "stn-go@santana-sdd-kit": true
  }
}
```

## Workflow

```text
idea ─▶ /stn:discuss ─▶ docs/raw/<slug>.md ─▶ /stn:specify ─▶ docs/refined/<slug>/
                                                                    │
/stn:craft <refined feature or description> ◀───────────────────────┘
  classify ─▶ open ─▶ plan ─▶ implement ─▶ test ─▶ build ─▶ review ─▶ close
                                                                        │
                                          feature/NNN-<slug> ─▶ pull request into develop

develop ─▶ /stn:fix      ─▶ fix/<slug>     ─▶ /stn:close           ─▶ pull request into develop
develop ─▶ /stn:release  ─▶ release/X.Y.Z  (+ /stn:changelog)    ─▶ pull request into master ─▶ /stn:release finish
master  ─▶ /stn:hotfix   ─▶ hotfix/<slug>  ─▶ /stn:close           ─▶ pull request into master ─▶ /stn:release finish
develop ─▶ /stn:document ─▶ chore/docs-<slug>                      ─▶ pull request into develop
```

`/stn:craft` runs the whole sequence without stopping, records the last step it completed, and picks up from there after any interruption. `/stn:status` shows every workflow and every feature in progress, and where each one stopped. Implement, test and build run once per [layer](plugins/stn/references/layers-and-gates.md): local first, then remote when the feature needs infrastructure services; the review closes the quality layer.

A fix reopens the feature whose behavior it corrects, records there what was wrong, how it was fixed and why, and passes the same gates. Once a release or hotfix pull request is merged, `/stn:release finish` tags the version on `master` and opens the back-merge into `develop`.

## Skills

| Skill | Purpose | Status |
|---|---|---|
| `/stn:discuss <topic>` | Discuss an idea until you say it is done; save the outcome to `docs/raw/` | available |
| `/stn:research <question>` | Research a subject on the web, keeping the sources available on request | available |
| `/stn:revisit <feature>` | Load a documented feature's context to answer questions and make decisions | available |
| `/stn:specify <raw document>` | Break a feature into work items in `docs/refined/<slug>/` | available |
| `/stn:classify <feature>` | Decide whether a feature is new or existing, with a confidence score | available |
| `/stn:open <feature>` | Open a new feature, or reopen an existing one, in `features/wip/` | available |
| `/stn:plan <feature>` | Write the specs, `tasks.json`, `progress.md` and `README.md` | available |
| `/stn:implement <feature>` | Implement the planned tasks | available |
| `/stn:test <feature>` | Run the tests, enforce the coverage thresholds, test concurrency | available |
| `/stn:build <feature>` | Validate the build: local checks, then CI and infrastructure for the remote layer | available |
| `/stn:review <feature>` | Code, performance and security review, each by an independent reviewer; every finding is fixed | available |
| `/stn:close [feature]` | Archive a finished feature or fix, push the branch and open the pull request | available |
| `/stn:craft <feature or description> \| resume` | Run the whole workflow, resumable | available |
| `/stn:fix <bug>` | Regular bug fix on `fix/<slug>`, from `develop`, recorded in the feature it corrects | available |
| `/stn:hotfix <bug>` | Urgent fix of the released version on `hotfix/<slug>`, from `master`, as a patch release | available |
| `/stn:release [version \| finish]` | Cut `release/X.Y.Z` from `develop` and open its pull request; `finish` tags it and opens the back-merge | available |
| `/stn:changelog [branch]` | Update `CHANGELOG.md` with exactly the changes in a release branch | available |
| `/stn:new-rule <rule>` | Add a project rule (`PATTERNS.md`) or a global rule (`~/.claude/rules/`) | available |
| `/stn:scan <behavior>` | Find where the code does something, or confirm that it does not | available |
| `/stn:explain <code reference>` | Explain a piece of code, and why it is the way it is | available |
| `/stn:document <feature>` | Document an existing feature that has no documentation, in `features/<slug>/` | available |
| `/stn:init` | Set a project up for the kit: `develop`, `.gitignore`, `PATTERNS.md` with the stack, the team's settings | available |
| `/stn:status` | Show the features in progress and where each workflow stopped | available |

## Language packs

| Pack | Stack | Status |
|---|---|---|
| `stn-go` | Go 1.26+, net/http, Gin, Fiber | available |
| `stn-python` | Python 3, pipenv, FastAPI, Flask, Django, Gunicorn | available |
| `stn-jvm` | Java 25, Kotlin 2, Gradle, Maven, Spring Boot, Quarkus, Ktor | available |
| `stn-ts` | TypeScript 6 and 7, Node.js, npm, pnpm, Yarn, Bun, Express, NestJS, React, Vue, Svelte | available |

A project's own skills take precedence over the packs: see [language adapters](plugins/stn/references/adapters.md).

## Conventions

- [Principles](plugins/stn/references/principles.md): language, precedence, traceability, evidence.
- [Project layout](plugins/stn/references/project-layout.md): folders, names, feature lifecycle.
- [Git flow](plugins/stn/references/git-flow.md): branches, commits, pull requests, versions.
- [Layers and gates](plugins/stn/references/layers-and-gates.md): local, remote and quality layers; coverage.
- [Fixes](plugins/stn/references/fixes.md): how a fix reopens its feature and records what was wrong, how it was fixed and why.
- [Releasing](plugins/stn/references/releasing.md): versions, version files, the changelog and tags.
- [tasks.json](plugins/stn/references/tasks-json.md): the task breakdown format, with its [schema](plugins/stn/schemas/tasks.schema.json) and an [example](plugins/stn/schemas/tasks.example.json).
- [Language adapters](plugins/stn/references/adapters.md): how the core delegates stack-specific work.

## Roadmap

1. **Foundation**: marketplace, core manifest, conventions. *(done)*
2. **Ideation**: `discuss`, `research`, `revisit`. *(done)*
3. **Refinement and planning**: `specify`, `classify`, `open`, `plan`. *(done)*
4. **Execution and quality**: `implement`, `test`, `build`, `review`. *(done)*
5. **Language packs**: `stn-go`, `stn-python`, `stn-jvm`, `stn-ts`. *(done)*
6. **Delivery**: `close`, `fix`, `hotfix`, `release`, `changelog`. *(done)*
7. **Orchestration**: `craft`, `status`. *(done)*
8. **Knowledge and rules**: `scan`, `explain`, `document`, `new-rule`, `init`. *(done)*

## Developing the kit

```bash
claude plugin validate .          # validate the marketplace and its plugins
claude --plugin-dir ./plugins     # try the plugins in one session, without installing them
```

The authoring rules are in [CLAUDE.md](CLAUDE.md).

## License

[MIT](LICENSE)
