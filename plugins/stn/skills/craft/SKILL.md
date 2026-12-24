---
name: craft
description: Run the whole workflow of a feature without stopping between its steps (classify, open, plan, then implement, test and build for each layer, review and close), from a refined feature or a description, and resume it from the last step completed after any interruption.
argument-hint: <refined feature or description> | resume [feature]
disable-model-invocation: true
---

# Craft

Request: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`, `${CLAUDE_PLUGIN_ROOT}/references/project-layout.md` and `${CLAUDE_PLUGIN_ROOT}/references/layers-and-gates.md`.

Run the workflow of one feature from its first step to its last, each step through its own skill with the Skill tool, one after the other, without asking the user whether to go on. The workflow state, `.stn/state/<name>.md`, records the last step completed. Only `stn-craft` writes it, and it records a step only once it finds the step's outcome in the files. Its name is the slug of the feature until stn:open gives the feature an id, and that id from then on.

## The steps

| Step | Skill tool call | Recorded when `stn-craft done` finds |
|---|---|---|
| classify | `stn:classify <source>` | the classification you give it, `new` or `existing` |
| open | `stn:open <source> new`, or `stn:open <source> existing <id>` | `features/wip/<id>/`, with its `feature/*` branch checked out |
| plan | `stn:plan <id>` | the five documents, with a `tasks.json` that passes `stn-tasks check`, all committed |
| implement, layer L | `stn:implement <id> L` | every task of layer L completed |
| test, layer L | `stn:test <id> L` | the latest tests gate entry of layer L in `progress.md` passed and is not stale |
| build, layer L | `stn:build <id> L` | the latest tests and build gate entries of layer L passed and are not stale |
| review | `stn:review <id>` | the three review tasks completed, and the gates of each layer still fresh |
| close | `stn:close <id>` | the feature archived in `features/<id>/`; stn:close deletes the state |

A layer has its steps only when `tasks.json` has tasks in it. `stn-craft next <name>` prints the next step and the exact call to make: follow it.

## 1. Start or resume

1. Run `stn-craft status`. It lists the workflow states and the features in progress.
2. Decide what the request asks for:
   - **Resume**: the request is empty, asks to resume or continue (retomar, continuar), or names a feature that has a state, by its id, number, slug or title. With no name and several states, take the state of the checked-out branch, or else ask which one, listing them. With no state at all, say so and ask what to build.
   - **Adopt**: it names a feature already open, `features/wip/<id>/` on its `feature/*` branch, that has no state. Check out the branch and run `stn-craft start <id> --feature`: classify and open count as done.
   - **New, from a document**: it names a refined feature (`docs/refined/<slug>/`) or a discussion document (`docs/raw/<slug>.md`), by its path, slug or title. Use only the exact and name matches of `${CLAUDE_PLUGIN_ROOT}/references/feature-lookup.md`. Run `stn-craft start <slug> --source <path>`.
   - **New, from a description**: anything else describes what to build, in whatever language. Write it, exactly as the user gave it, to a file in a temporary directory outside the repository. Derive the slug from it (`project-layout.md`), then run `stn-craft start <slug> --description-file <file>`.
3. When `stn-craft start` says the state already exists, this is a resume of that workflow.
4. When it warns that `.stn/` is not ignored, add the local-only block of `project-layout.md` to `.gitignore` right after the open step, on the feature branch. Commit that file alone, `chore: keep the local files of stn out of git`, naming it in the command (`git add .gitignore`, then `git commit -m <message> -- .gitignore`): stn:open leaves the move of a reopened feature staged, for stn:plan to commit.

## 2. Load the context

On a resume, load what the workflow had in memory before you run the next step:

1. Read the state file: its source, and its log, where each step left a line about its outcome, and where a question to the user may still wait for its answer.
2. Once the feature is open, check out its branch. Stop and ask if tracked files have uncommitted changes that are not the feature's. Then read:
   - the feature's `README.md`, `functional-spec.md`, `technical-spec.md` and `progress.md`;
   - the output of `stn-tasks next features/wip/<id>/tasks.json`;
   - the output of `git log --oneline origin/<base>..HEAD`, with the base that `stn-feature base` prints.
3. Look at what the interrupted step left, with `git status` and `git diff`. Uncommitted changes to the feature's files are that step's work in progress: the step continues from them instead of starting over.

Tell the user in two or three lines where the workflow stopped and what comes next. Then go on without waiting.

## 3. Run the steps

Repeat until the workflow is finished:

1. Run `stn-craft next <name>`. It prints the next step and its call.
2. On a resume, first check whether that step had already finished when the workflow stopped: run `stn-craft done <name> <step> [layer]`. When it records the step, go back to 1. When it refuses, run the step.
3. Run the step: invoke its skill with the Skill tool, with the call that `stn-craft next` printed. When the review has perspectives left from an interrupted run, it prints one call for each: make them in order. Never do the work of a step yourself instead of its skill, even to save time or budget. The skill runs every check of its gate, through the adapters of the stack, and records the evidence: running its commands yourself does not count.
4. When the skill returns, record the step: `stn-craft done <name> <step> [layer] --note "<its outcome, in one line>"`.
   - For classify, add `--classification new` or `--classification existing`, `--confidence`, and `--match` with the feature id it matched or the code it found.
   - For open, add `--feature <id>`. From then on, the name of the state is the feature id.
   - It prints the next step: go on with it at once. Each step ends its report with a "Next step" for users who run it alone. That line is not a stop for you.
5. When `stn-craft done` refuses, the step is not finished, and the message says what is missing. Finish it, with the step's own skill when the gap is that skill's work, such as a task still to do or a gate entry that is stale or failed. Then record it again. Never record a step that did not finish, and never skip one.

The note is the memory of the workflow: write in it what a later resume needs. Examples: the tasks per layer after plan, the fixes made by test or build, the warnings left by the review.

When you lose track of where the workflow is, for example after the conversation was compacted, run `stn-craft next <name>` and read the state file again. They are the truth, not your memory.

## 4. Questions and failures

Run each next step without asking for confirmation: the user started the workflow to have it run. Stop only for a decision that is the user's to make, such as:

- an ambiguous classification: ask the question stn:classify gives, then record `new` or `existing` from the answer, with a note saying the user chose it;
- uncommitted changes that are not the feature's;
- a change of behavior or scope;
- a gate that cannot pass;
- an action on real infrastructure.

Ask once, clearly, with the options. Before you ask, write the question in the log, since the session may end before the answer comes: `stn-craft note <name> "<what the step found, the question and the options>"`. When the user answers, go on with the same step, then with the rest of the workflow.

On a resume, a question at the end of the log is still open. When the request answers it, use the answer. When the step was waiting only for that answer, record the step from it instead of running the step again. For classify, the note holds the confidence and the match.

When a step fails and the answer does not unblock it, stop and report the step, what failed, what you tried and the options. The state still names the last step completed, so `/stn:craft <id>` resumes from there, as many times as it takes.

## 5. Close and report

1. Before you run the close step, read the log of the state: stn:close deletes the state once it is done.
2. Run `stn:close <id>`. When the state still exists afterwards, run `stn-craft done <id> close`. It deletes the state once the feature is archived.
3. Report the workflow in a few lines:
   - the feature and its branch;
   - the pull request, opened or printed;
   - the steps and their outcomes, from the log;
   - the review warnings;
   - the decisions and assumptions the user should check.

   Next step: the review and merge of the pull request.
