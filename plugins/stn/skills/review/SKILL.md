---
name: review
description: Review the changes of a feature from three perspectives, code quality, performance and security, each by an independent reviewer that did not write the code, then fix every finding and record the warnings, completing the three review tasks of the quality layer. Use when the user asks to review a feature or its code (revisar, code review), or as the stn:craft step that follows the last build.
argument-hint: <feature id> [code | performance | security]
---

# Review

Feature and perspective: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`. Findings, warnings and the quality gate are defined in `${CLAUDE_PLUGIN_ROOT}/references/layers-and-gates.md`.

## 1. Prepare

1. Find the feature with `${CLAUDE_PLUGIN_ROOT}/references/feature-lookup.md`, and check out its branch.
2. Check that layers 1 and 2 are done: every task of theirs is completed (`stn-tasks next features/wip/<id>/tasks.json` lists only review tasks), and the latest test and build gate entries in `progress.md` passed and are not stale (`layers-and-gates.md`): `git diff --name-only <recorded commit> HEAD` lists only files in `features/wip/<id>/`. If not, say what is missing and stop. If the user asks for the review anyway, run it, but complete no review task.
3. The perspectives: the one given, or else all three, in this order: code, performance, security. Each one is a layer 3 task: `Code review`, `Performance review` and `Security review`.

If the user asks only for a report, run the inspections of step 2, report what they found and stop: change nothing and complete no task.

## 2. Review each perspective

For each perspective, in order:

1. Run `stn-tasks status features/wip/<id>/tasks.json <task> "in progress"`.
2. Run `stn:inspect <id> <perspective>` with the Skill tool. It reviews the branch in a fresh, read-only context that does not see this conversation, and reports findings and warnings.
3. Fix every finding, with the fix it proposes or a better one, and commit following the commit rules of `${CLAUDE_PLUGIN_ROOT}/references/git-flow.md`. When a fix needs the user's decision, such as a change of behavior or a trade-off, ask.
4. A finding can be dismissed only with evidence that it is wrong: the code at a given line already handles it, or a project rule allows it. Write the dismissal in the task's entry in `progress.md`, with `path:line` and the reason: the next inspection reads it there. Never dismiss a finding to make the gate pass.
5. After the fixes, run the gates again by invoking stn:test and then stn:build with the Skill tool, for layer 1 and, when the feature has layer 2 tasks, for layer 2. Running their commands yourself does not count: those skills run every check of the gate, the smoke tests included, and record a fresh gate entry in `progress.md`. Then run stn:inspect for the same perspective again. Repeat until it reports zero findings.
6. Record the result. In `progress.md`, add the task's entry: the inspections run, the findings fixed with their commits, the dismissals with their reasons, and the warnings. In `README.md`, under "Review", add the perspective's result and its warnings, each with `path:line`, the problem and the suggested fix.
7. Run `stn-tasks status features/wip/<id>/tasks.json <task> completed`, but only when the latest test and build gate entries passed and are not stale, checked as in step 2 of Prepare.

## 3. Report

For each perspective: the findings fixed, the warnings, the dismissals and the number of inspections. Next step: `/stn:close <id>`.
