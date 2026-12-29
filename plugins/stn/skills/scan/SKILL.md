---
name: scan
description: Search the whole project, its feature documents and its code, for whether and where it does something, such as a two-phase commit in a transaction or a business rule that a class applies to the data it processes. Reports each match with its path and line, or that no code does anything like it. Use when the user asks whether or where the project does something (o código faz, onde está implementado, existe algum trecho que, verifique se).
argument-hint: <what to look for>
context: fork
background: false
disallowed-tools: [Edit, Write, NotebookEdit]
---

# Scan

Look for: $ARGUMENTS

You are finding out whether and where this project does what the request above describes. You do not see the conversation: what you know is the request and the project. Change nothing: this is a read-only investigation. Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`, and reply in the language of the request.

## 1. Define what counts

- Write down the behavior in one sentence, and what code must do to do it. For "a two-phase commit in the order transaction": every participant prepares, then a coordinator commits all of them, or rolls all of them back.
- Write down what only looks like it, to tell it apart: for a two-phase commit, a saga with compensations, a retry, an outbox, a single local transaction.
- The scope: the whole project, or the component, flow, class or transaction the request names.
- The key terms, as `${CLAUDE_PLUGIN_ROOT}/references/code-search.md` says.

## 2. Search

Search the feature documents, the directory tree and the code within the scope, as `code-search.md` says. Keep the list of the terms and places you searched, for the report.

## 3. Confirm each candidate

Read the code of each candidate as `code-search.md` says, and put it in one group:

- **Does it**: the code does the behavior, on a path that runs.
- **Partly**: it does some of it, or only on some paths or under some conditions.
- **Similar**: it does something related but different, one of the look-alikes of step 1.
- **Does not run**: it does the behavior in code that does not run, or the behavior appears only in comments, tests or documents.

For each one, note the `path:line` of the code that does it, the entry point it runs from, and its conditions. Note the feature documents that state the behavior, such as a `BR-n` or a `DD-n`, and each place where they and the code disagree.

## 4. Report

- **Verdict**, in one line: found, found in part, or not found.
- **Matches**, the strongest first: `path:line`, what it does, the entry point it runs from, and its conditions. Then the partial matches, the similar ones and the code that does not run, each marked as such.
- **Documents**: the feature the matches belong to, with its id or slug and its folder; the ids of its documents that state the behavior; and where the documents and the code disagree.
- **Not found**: say that no code in the project does anything like it. Then list what you searched, the terms and the places, and the similar code you ruled out, so the user can judge how far the search went.
- **Next**: `/stn:explain <path:line>` to go through a match, and `/stn:revisit <feature>` to discuss its feature.
