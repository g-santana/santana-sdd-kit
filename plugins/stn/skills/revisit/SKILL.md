---
name: revisit
description: Recall a feature that was already discussed, specified or built (its definition, decisions, implementation, limitations and pending items) and keep its context loaded to answer questions, make decisions or discuss changes. Use when the user names or describes an existing feature and wants to remember or question it (relembrar, revisitar, o que decidimos sobre, como funciona a feature).
argument-hint: <feature id, name or description>
---

# Revisit

Feature: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`.

## 1. Find the feature

Use `${CLAUDE_PLUGIN_ROOT}/references/feature-lookup.md`. Load nothing until you know which feature it is.

## 2. Load its context

Read whatever exists for the feature, at every stage it reached:

1. The `README.md` of its feature folder: what was implemented, before and after, decisions, coverage.
2. `functional-spec.md` and `technical-spec.md`.
3. `tasks.json` and `progress.md`: what is done, what is left, what was learned.
4. `.stn/state/<id>.md`, when the feature is in progress: where the workflow stopped.
5. `docs/refined/<slug>/` and `docs/raw/<slug>.md`: the work items, and the original discussion with the options set aside and the open questions.
6. The history: `git log --oneline -- <feature folder>`, and the commits that mention the feature id (`git log --oneline --grep=<id>`).

Do not read the feature's code up front. Read it when a question needs it, starting from the files listed in `tasks.json`.

## 3. Brief the user

In a few lines, in the user's language:

- What the feature is, its stage (discussed, refined, in progress and at which step, finished, documented) and where it lives.
- The key decisions, and the main alternatives set aside.
- Limitations, known issues and review warnings.
- What is pending: open questions, tasks not completed, follow-ups.

Then say you are ready for questions.

## 4. Stay with the feature

Until the user moves on, answer questions about this feature from its documents and its code:

- Say where each answer comes from (`path:line`), and say when the documents do not cover something.
- When the code and the documents disagree, point it out: the code shows what the system does, the documents what was intended.
- Do what the user asks about the feature. Documentation fixes can be made directly. A change in behavior is a change to an existing feature: offer to define it with stn:discuss, which keeps this context, and to build it with stn:craft. If the user wants the change made right away, make it.
- When the questions turn into deciding improvements or changes, suggest continuing in a stn:discuss session.
- If a stn:discuss session is active, this context feeds it: when the user is done with the feature, go back to the discussion.
