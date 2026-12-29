---
name: status
description: Show where the work on the project stands, without changing anything. It lists the stn:craft workflows and where each stopped, the features in progress on every branch with their tasks and gates, the branches not merged into their base yet, and their pull requests. Use when the user asks what is in progress or where the work stopped (o que está em andamento, onde parei, status das features).
---

# Status

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`. Change nothing: no checkout, no commit, no edit.

1. When the project has a remote, run `git fetch origin --prune --quiet`, so that the branches of origin are current. When it fails, say so, and show what the local copy knows.
2. Run `stn-craft status`. It lists:
   - the workflow states in `.stn/state/`, each with the last step completed and the next one;
   - the features in progress: each `features/wip/<id>/` on a `feature/*`, `fix/*` or `hotfix/*` branch, local or only on origin, with its tasks per layer, its latest gate entries, fresh or stale, and its workflow state;
   - the branches not merged into their base yet, besides those of the features in progress: features and fixes already closed and `chore/*` branches whose pull request waits, and open release and hotfix branches. A branch merged by squash or rebase shows as not merged, since its own commits are not on its base.
3. Add the open pull requests of those branches when the host's CLI is authenticated: `gh pr list --state open --json number,headRefName,baseRefName,isDraft,url`, or `glab mr list --output json`. Otherwise, leave them out and say so.
4. Report in the user's language:
   - a table of the features in progress: the feature, its branch, where it stands, and its pull request. Where it stands is the last step completed and the next one, or, without a workflow state, its tasks and gates;
   - the workflows whose feature is not open yet, and the branches waiting for their merge;
   - for each item, the command that moves it forward, such as `/stn:craft <id>` to resume a workflow, `/stn:close <id>` when every task and gate passed, or `/stn:release finish` once a release pull request is merged.

When nothing is in progress, say so in one line.
