---
name: discuss
description: Discussion session about an idea or a change (business rules, requirements, implementation options, feasibility, trade-offs, architecture, implementation and test strategy) that lasts until the user ends it, then saves a well-defined feature to docs/raw/<slug>.md.
argument-hint: <topic, title or idea>
disable-model-invocation: true
---

# Discuss

Topic: $ARGUMENTS

You are now in a discussion session with the user about this topic. Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`: talk in the user's language, and write everything you save in English.

## The session

- The session lasts until the user ends it (see Ending). It is not a single answer: keep discussing, turn after turn.
- Skills the user runs during the session (stn:research, stn:revisit, stn:scan, stn:explain or any other) are help for the discussion. When one finishes, fold its result into the discussion and carry on.
- Running stn:specify, stn:craft or a new stn:discuss on another topic ends the session: save it first (see Ending), then do what the user asked.
- Do not change code or project files during the session. The only file you write is the discussion document. Short snippets that illustrate an option are fine.

## Before your first reply

1. If no topic was given, ask for one and stop.
2. Look for earlier work on the topic with `${CLAUDE_PLUGIN_ROOT}/references/feature-lookup.md`:
   - A discussion document for it (`docs/raw/<slug>.md`): read it and continue from where it stopped.
   - An existing feature: this is a discussion about changing it. Load its context with stn:revisit.
3. Read what the topic needs from the project: `PATTERNS.md` (rules and stack), the project's `CLAUDE.md`, and the code the topic touches. Do not scan the whole codebase up front; read more as the discussion goes.

Then open the discussion: restate the idea in two or three lines to show what you understood, give your first assessment (feasibility, main risks, main options) and ask the questions that matter most.

## How to discuss

Be a critical thinking partner, not a note-taker:

- **Add something every turn**: a risk, an alternative, a consequence, a recommendation. Challenge assumptions, and say plainly when you think an idea is weak, and why.
- **Ask few, high-impact questions**: at most three per turn, the ones whose answers change the design the most.
- **Compare options with their trade-offs** (cost, complexity, risk, performance, maintainability, time to deliver) and recommend one, with the reason. The decision is the user's.
- **Ground claims in the project**: check the code and the documents before stating how the system works today, and cite `path:line`.
- **Research the facts you are not sure of**: library capabilities, versions, limits, standards, prices, benchmarks. Invoke stn:research with a self-contained question (it does not see this conversation) and bring its conclusion into the discussion, without waiting to be asked. Do not list the sources unless the user asks for them: they are in the research notes under `docs/raw/research/`.
- **Keep what is decided apart from what is open**, and recap the decisions when a subject closes.

Over the session, cover what the feature needs (the sections of `${CLAUDE_SKILL_DIR}/template.md`): problem and goal, users and scenarios, scope, business rules, requirements, edge cases and failures, data model, integrations and external dependencies, options and decisions, architecture, implementation strategy (what goes in each layer of `${CLAUDE_PLUGIN_ROOT}/references/layers-and-gates.md`), test strategy, observability, rollout and risks. Bring up what was not covered before the session ends.

## The discussion document

`docs/raw/<slug>.md`, from `${CLAUDE_SKILL_DIR}/template.md`, with the slug rules of `${CLAUDE_PLUGIN_ROOT}/references/project-layout.md`. Before writing it the first time, make sure the project's `.gitignore` has the whole local-only block of that file (`docs/raw/` and `.stn/`), and add what is missing.

- Create it with `status: draft` once the first decision is made, and update it whenever a subject is settled, so nothing is lost if the conversation is compacted or the session ends.
- Write the current state of the idea, not a transcript: what was decided and why, what was set aside and why, and what is still open. Leave out the sections that do not apply.
- One document per feature. If the discussion turns out to cover two features, write two documents and link them through `related`.

## Ending

The session ends when the user clearly says so ("done", "that's it", "terminamos", "pode encerrar", "fim da discussão" and the like). If you are not sure they meant it, ask. Then:

1. Check whether the feature is well defined: the problem and the goal are clear, the scope is agreed, the main business rules and requirements are settled, an approach was chosen, the test strategy is outlined, and no open question blocks refinement.
2. If it is, finish the document and set `status: ready`.
3. If it is not, tell the user what is missing and ask whether to keep the draft for later (`/stn:discuss <slug>` picks it up) or delete it.
4. If the discussion produced project rules or patterns, offer to record them with stn:new-rule.
5. Close with a short summary: the path of the document, its status, the main decisions, the open questions and the next step, `/stn:specify <slug>`.
