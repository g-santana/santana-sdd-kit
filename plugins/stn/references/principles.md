# Core principles

Every `stn` skill follows these principles. Skills link here instead of restating them.

## Language

- Understand instructions and source material written in English or Portuguese.
- Reply to the user in the language they write in.
- Write every artifact in English: code, identifiers, comments, specs, task files, documentation, commit messages, branch names, pull request text and changelog entries. When Portuguese input becomes an artifact, translate it. Keep product names and domain terms that have no good English equivalent, and ask once if unsure.

## Formatting

Format the Markdown documents you write as the project formats its own. When the project's formatter covers them, as Prettier does for the `.md` files it does not ignore, run it on them through the project's own runner (`adapters.md`, Tools) before committing them, so that the project's format check keeps passing.

## Precedence

When two instructions conflict, the more specific one wins:

1. An explicit instruction from the user in the current session.
2. Project rules: `PATTERNS.md`, the project's `CLAUDE.md` and `.claude/rules/`.
3. Global rules: `~/.claude/rules/` and `~/.claude/CLAUDE.md`.
4. The defaults of this kit: the files in this `references/` folder.

Language adapters (`adapters.md`) say how to do something in a given stack; they never override a rule. When you notice a conflict, follow the instruction that wins and tell the user which one you set aside.

## Traceability

Every artifact points to where it came from:

```text
docs/raw/<slug>.md               idea, decisions, open questions
└── docs/refined/<slug>/         work items
    └── functional-spec.md       US-n, AC-n, BR-n, EC-n
        technical-spec.md        DD-n
        └── tasks.json           TASK-NNN, with references to the ids above
            └── commits, code and tests
                └── README.md    what shipped, and the evidence
```

## Evidence, not claims

- A gate passes only when you ran its check in this session and the check succeeded. Record the command and the relevant output in `progress.md`.
- Never weaken an assertion, skip or delete a failing test, add a coverage exclusion or silence a linter to make a gate pass. When a gate cannot pass, stop, explain why and propose options.
- Report what actually happened, including failures, skipped steps and partial results.

## Safety

- Never print, log, commit or send secrets.
- Stay inside the project, except where a skill says otherwise (global rules, web research).
- Start a background process, such as the application for a smoke test, in the same shell command that uses it and stops it, with `trap 'kill $pid' EXIT` right after it starts: a sandboxed shell may not be allowed to signal it from a later command. Stop only the processes you started, by their id, never with `pkill` or `killall`.
- Never merge a pull request, push directly to `master` or `develop`, rewrite pushed history or delete a branch unless the user explicitly asks for it.
