# Project layout

The files and folders `stn` skills read and write in a project. Paths are relative to the project root: the top level of the git repository.

```text
<project root>/
├── PATTERNS.md                    project rules, patterns and stack profile
├── CHANGELOG.md                   release notes
├── docs/
│   ├── raw/                       local only, not versioned
│   │   ├── <slug>.md              outcome of a discussion
│   │   └── research/<topic>.md    research notes and their sources
│   └── refined/
│       └── <slug>/                work items of one feature
│           ├── epic.md            the feature as a whole
│           ├── 01-<item>.md
│           └── 02-<item>.md
├── features/
│   ├── wip/
│   │   └── NNN-<slug>/            feature in progress
│   ├── NNN-<slug>/                finished feature
│   └── <slug>/                    existing feature, documented after the fact
└── .stn/                          local only, not versioned
    └── state/
        └── <feature-id>.md        stn:craft workflow state, named by the slug until stn:open gives the id
```

## What is versioned

| Path | Versioned | Written by |
|---|---|---|
| `PATTERNS.md` | yes | stn:init, stn:new-rule; its `Release` section, stn:release (`releasing.md`) |
| `CHANGELOG.md` | yes | stn:changelog, in the format of `releasing.md` |
| `docs/raw/` | **no** | stn:discuss, stn:research |
| `docs/refined/` | yes | stn:specify |
| `features/` | yes | stn:open, stn:plan, stn:implement, stn:test, stn:build, stn:review, stn:close, stn:fix, stn:hotfix, stn:document |
| `.stn/` | **no** | stn:craft, through `stn-craft`; stn:close deletes the state of the feature it closes |

Before writing to a local-only path, check that the project's `.gitignore` has these lines, and add them if they are missing:

```gitignore
# stn: local only
docs/raw/
.stn/
```

## PATTERNS.md

The project's own rules and profile, which take precedence over the defaults of this kit (`principles.md`). stn:init creates it from `${CLAUDE_PLUGIN_ROOT}/skills/init/templates/PATTERNS.md`. Its sections, each one optional:

| Section | Content | Defined in |
|---|---|---|
| `Stack` | the components: path, language pack, languages and frameworks | `adapters.md` |
| `Skills` | the local skills that take the place of a pack's adapter | `adapters.md` |
| `Rules` | the project's development rules and patterns | stn:new-rule |
| `Coverage exclusions` | the code left out of coverage, each with its reason | `layers-and-gates.md` |
| `Release` | the files that hold the version | `releasing.md` |

The project's `CLAUDE.md` imports it with an `@PATTERNS.md` line, so that its rules apply in every session, and not only in the skills of this kit.

## Names

- **Slug**: the short name of a feature, fix or topic. English, lowercase ASCII letters and digits separated by single hyphens (kebab-case), derived from the title and translated when the title is in Portuguese. Keep it short enough for its branch name to fit in 40 characters (`git-flow.md`): at most 28 characters for a feature slug. Example: `session-refresh`.
- **Feature id**: `NNN-<slug>`, where `NNN` is a 3-digit sequence number. Example: `007-session-refresh`.
  - The next number is one more than the highest number in use, looking at `features/` and `features/wip/` in the working tree and on `origin/develop`, and at the local and remote `feature/NNN-*` branches. The first feature is `001`.
  - A number is never reused. A feature keeps its id for life, including when it is reopened.
- **Documented feature**: `features/<slug>/`, with no number. It keeps that name if it is reopened later.
- **Raw document and refined folder**: `docs/raw/<slug>.md` and `docs/refined/<slug>/` share the same slug.
- **Refined items**: `NN-<item-slug>.md`, numbered from `01` in build order, next to the `epic.md` of their folder.

## Feature lifecycle

```text
new feature        stn:open     creates   features/wip/NNN-<slug>/
existing feature   stn:open     moves     features/<id>/       → features/wip/<id>/
fixed feature      stn:fix      moves     features/<id>/       → features/wip/<id>/
                   stn:hotfix
finished feature   stn:close    moves     features/wip/<id>/   → features/<id>/
```

Move a feature folder with `git mv` when it is tracked, so its history follows it. A fix reopens the feature on its `fix/*` or `hotfix/*` branch instead of a `feature/*` one (`fixes.md`).

## Feature folder

| File | Content | Written by |
|---|---|---|
| `functional-spec.md` | problem, goal, scope in and out, success metrics, user stories, acceptance criteria, business rules, edge cases, dependencies on external conditions, risks, intended user experience | stn:plan |
| `technical-spec.md` | executive summary, architecture overview, affected infrastructure (new or existing), design decisions, data model changes, component changes, tests, security and performance impact, metrics added, changed or removed | stn:plan |
| `tasks.json` | task breakdown (`tasks-json.md`) | stn:plan; kept current by the execution steps |
| `progress.md` | tasks done and remaining; for each task, the files changed, the gate evidence and what was learned | stn:plan; every execution step |
| `README.md` | what was implemented, before and after, affected files, affected metrics, key design decisions, current test coverage, review results and warnings; the fixes made after the feature closed, each with what was wrong, how it was fixed and why (`fixes.md`) | stn:open (a placeholder), stn:plan; stn:implement, stn:test, stn:review, stn:close; stn:fix, stn:hotfix |
