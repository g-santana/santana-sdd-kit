---
name: explain
description: Explain a piece of code, given as a file with or without lines, a class, an interface, a function or a method. It says what the code does, how it fits in the project, and why it is written that way, from the feature documents, the project rules and the git history. Use when the user asks what some code does or why it is the way it is (explique, o que faz, por que esse código, como funciona).
argument-hint: <file[:lines] | class | interface | function>
---

# Explain

Code: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`. Explaining changes nothing.

## 1. Find the code

- **A path**, with or without lines, such as `src/store.ts`, `src/store.ts:33`, `src/store.ts:30-45` or `src/store.ts#L33`: read it. Lines belong to a function or a class: read all of it, and explain the lines given within it.
- **A name**, such as `TodoStore`, `TodoStore.all` or `session.Refresh`: find its definition with the Grep tool, through the declarations of the project's languages, such as `func`, `def`, `class`, `interface`, `type`, `fun`, `function` and `const <name> =`. A qualified name narrows the search. When several definitions match, prefer the one the current branch changes. Otherwise, list them, each with its `path:line` and its signature, and ask which one.
- **A description**, such as "the function that validates the title": search as `${CLAUDE_PLUGIN_ROOT}/references/code-search.md` says, and name the code you chose.
- **Nothing matches**: say so, with what you searched, and stop.

## 2. Read around it

Read as far as the explanation needs:

- what it calls in the project, and what that does;
- who calls it, up to the entry points it serves, such as routes, handlers, consumers and jobs;
- its tests: the ones that call it, and the ones that go through the entry points it serves, such as requests to its route. What they check is the behavior someone meant, edge cases included;
- the configuration it reads: keys, flags and environment variables.

## 3. Find the why

Look for the reasons in this order, and note the source of each one:

1. **Its feature**: the feature folders, in `features/` and `features/wip/`, whose `tasks.json` lists the file, or whose `README.md` or `technical-spec.md` names it. Read their design decisions (`DD-n`), business rules (`BR-n`), edge cases (`EC-n`) and acceptance criteria (`AC-n`) about this code, and the entries under "Fixes" in the README.
2. **The project rules**: `PATTERNS.md`, `CLAUDE.md` and `.claude/rules/`. A rule often explains a pattern.
3. **Other documents**: `docs/refined/`, `docs/raw/` when it exists, architecture decision records, `docs/` and `CHANGELOG.md`.
4. **The history**: `git log -L <start>,<end>:<file>` for some lines, or `git log --follow -- <file>` for a whole file, and `git blame -w -C -L <start>,<end> <file>`. The messages of the commits that wrote or changed the code, and of their pull requests, often say why.
5. **The comments** in the code.

## 4. Explain

Answer in the user's language, at the length the code needs: a few lines get a short answer, a class an overview and then its parts.

- **What it does**, in one or two sentences.
- **How**: the steps, with `path:line`. Cover inputs and outputs, and side effects such as writes, network calls and shared state. Cover the errors and how they surface, and concurrency when the code runs concurrently.
- **Where it fits**: who calls it, what it calls, and the flow it is part of.
- **Why**: each reason with its source, such as `DD-2 in features/007-session-refresh/technical-spec.md`, commit `a1b2c3d` ("fix(session): ..."), or a rule of `PATTERNS.md`. When no source gives a reason, say so, and give the reason you infer, marked as an inference.
- **Notes**, when there are any: where the code and the documents disagree, surprising behavior, and risks.

Then answer the follow-up questions about this code the same way. A change the user asks for is a new request. A bug goes to stn:fix, and a change in behavior to stn:craft, unless the user wants it made right away.
