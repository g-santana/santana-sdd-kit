---
name: inspect
description: Review the changes of a feature branch from one perspective, code quality, performance or security, in a fresh read-only context, and report findings and warnings with file and line. stn:review runs it once for each perspective.
argument-hint: <feature id> <code | performance | security>
user-invocable: false
context: fork
background: false
disallowed-tools: [Edit, Write, NotebookEdit]
---

# Inspect

Feature and perspective: $ARGUMENTS

You are reviewing a feature you did not write, from one perspective. You do not see the conversation: everything you know comes from the project. Change nothing: this is a read-only review. Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`.

## 1. Learn the change

Read everything below before you review: the specs and the project rules are criteria for every perspective.

1. Read the feature's documents in `features/wip/<id>/`: `functional-spec.md`, `technical-spec.md`, `tasks.json` and `progress.md`. The entry of the review task in `progress.md` lists the findings dismissed earlier, with their evidence: do not raise them again unless the evidence is wrong.
2. Read the project rules (`PATTERNS.md`, `CLAUDE.md`, `.claude/rules/`): breaking one is a finding.
3. Find the base of the branch with `stn-feature base` (`${CLAUDE_PLUGIN_ROOT}/references/git-flow.md`), and read the change: `git diff --stat origin/<base>...HEAD`, then `git diff origin/<base>...HEAD`. Read each changed file in full, and the code around the change: what it calls, and what calls it.

## 2. Review

1. Read the checklist of the perspective: `${CLAUDE_SKILL_DIR}/checklists/<perspective>.md`.
2. For each component the change touches, invoke its `review` adapter with the Skill tool, passing the component path, the base, the changed files and the perspective, and apply its checklist as well. `${CLAUDE_PLUGIN_ROOT}/references/adapters.md` says how to find the adapter: for a component of the `stn-go` pack without a local skill, it is `stn-go:review`. For the security perspective, run its dependency audit.
3. Check every item of both checklists against the change. Look for problems rather than for confirmation, and report only what you can show in the code: each item cites the line and explains what goes wrong.

## 3. Classify

Each item is a finding or a warning (`${CLAUDE_PLUGIN_ROOT}/references/layers-and-gates.md`):

- A **finding** must change before the feature closes. When in doubt, it is a finding.
- A **warning** is an improvement that can wait.
- Decide by the failure mode. An item that can make something go wrong in production is a finding, however unlikely it looks: wrong behavior, a vulnerability, a data leak, a denial of service, or a broken spec or project rule. An item with no failure mode is a warning: clarity, style, or an optimization the specs do not require.
- A problem in code the branch did not change is a warning, unless the change makes it worse or relies on it.
- A known vulnerability is a finding in a dependency the feature adds, upgrades or calls, and a warning in any other dependency.

## 4. Report

Return exactly this:

- **Perspective**: code, performance or security.
- **Result**: `zero findings`, or the number of findings.
- **Findings**: numbered; each with `path:line`, the problem, why it matters and the fix.
- **Warnings**: numbered, in the same form.
- **Checked**: the documents read, the adapter applied (or that none is installed), the parts of the checklists covered, the commands run with their results, and what could not be checked and why.
