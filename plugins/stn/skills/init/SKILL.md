---
name: init
description: Set a project up for the stn kit, or check that it is set up. It covers the develop branch of the git flow, the .gitignore lines of the kit's local files, PATTERNS.md with the project's stack, the import that makes Claude follow PATTERNS.md in every session, the project settings that offer the kit to the whole team, and the language packs the stack needs. It adds only what is missing, so it can run again at any time.
disable-model-invocation: true
---

# Init

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`, `${CLAUDE_PLUGIN_ROOT}/references/project-layout.md` and `${CLAUDE_PLUGIN_ROOT}/references/git-flow.md`.

## 1. Look

Change nothing yet. Find out:

1. **The repository**: its root, `git rev-parse --show-toplevel`. When the project is not a git repository, stop, and offer `git init -b master`. Note whether it has a commit yet, and whether it has an `origin` remote. When it has one, run `git fetch origin --prune`.
2. **The branches**: `master` and `develop`, locally and on `origin`. The git flow of this kit needs `master` as the production branch. When the project's production branch has another name, such as `main`, stop and explain: renaming it is the user's decision, since it affects everyone who uses the repository, and the settings of its host.
3. **The local files**: the lines of `project-layout.md` (What is versioned) in `.gitignore`.
4. **`PATTERNS.md`**: whether it exists, and which of its sections it has (`project-layout.md`, PATTERNS.md).
5. **The stack**: the components of the project, as `${CLAUDE_PLUGIN_ROOT}/references/adapters.md` says (Stack profile). Give each one its path, its pack, and its languages and frameworks, with the versions its manifests declare. Read the manifests and the framework imports, and do not guess.
6. **The language packs**: whether the pack of each component is installed. The list of skills available to you in this session names the skills of each installed pack, such as `stn-ts:implement`.
7. **`CLAUDE.md`**: `CLAUDE.md` or `.claude/CLAUDE.md`, and whether it has an `@PATTERNS.md` line. Note an `AGENTS.md`: Claude Code reads it only while the project has no `CLAUDE.md`.
8. **The team settings**: whether `.claude/settings.json` declares the marketplace of this kit and enables its plugins, as `${CLAUDE_SKILL_DIR}/templates/settings.json` does.
9. **The host**: whether `gh` or `glab` is authenticated, for the pull request.

When nothing is missing, say that the project is set up, show its stack, and stop.

## 2. Propose

Show what you found and the changes, then ask once whether to go ahead, and which changes to leave out:

- create `develop` from `master`, and push it;
- add the `.gitignore` lines;
- create `PATTERNS.md` with its `Stack` section, or add the `Stack` section it lacks;
- add the `@PATTERNS.md` line to `CLAUDE.md`, or create a `CLAUDE.md`;
- offer the kit to the team in `.claude/settings.json`;
- the branch, the commits and the pull request that carry them (section 3).

Make only the changes the user accepts.

## 3. Set it up

Run the steps one at a time, and check the result of each one before the next: when a step fails, stop and report it.

1. **`develop`**: when it is missing, create it from `master`, with `git branch develop origin/master`, or from the local `master` without a remote. Push it: `git push -u origin develop`.
2. **The branch**: check that tracked files have no uncommitted changes, and ask the user what to do with them if they do. Then create `chore/stn-setup` from `origin/develop`, as `git-flow.md` says.
3. **`.gitignore`**: add the lines, and commit the file alone: `chore: keep the local files of stn out of git`.
4. **`PATTERNS.md`**: create it from `${CLAUDE_SKILL_DIR}/templates/PATTERNS.md` with the stack found, or add the `Stack` section it lacks, and leave the rest of the file as it is.
5. **`CLAUDE.md`**: add the line `Project rules, patterns and stack: @PATTERNS.md`, outside any code block. Without a `CLAUDE.md`, create one with a `# <project name>` heading and that line. When the project has an `AGENTS.md`, add `@AGENTS.md` to the new file too, so that Claude Code still reads it.
6. Format both files (`principles.md`, Formatting), and commit them: `docs: add the project patterns for stn`.
7. **`.claude/settings.json`**: add the marketplace and the plugins of `${CLAUDE_SKILL_DIR}/templates/settings.json`: `stn`, and the pack of each component. Keep every other setting of the file, and never touch `.claude/settings.local.json`. Commit it: `chore: offer the stn kit to the team`. Claude Code may refuse to write its settings files: then give the user the JSON to merge, and go on.
8. **The pull request**: push the branch and open its pull request into `develop` as `git-flow.md` says (Opening a pull request), titled `chore: set the project up for stn`. Its body: what was set up, one line per change; the `Stack` table; the packs each developer installs; and what is left to the user, such as settings that Claude Code refused to write.

**A repository with no commit yet**: make the changes of steps 3 to 7 on `master`, as its first commits, the only ones ever made directly on it. Then create `develop` from `master`, push both when there is a remote, and skip steps 1, 2 and 8.

## 4. Report

Report what was found, what was done, and the pull request. When it could not be opened, the report holds its title, its address and its whole body, in a fenced code block (`git-flow.md`, Opening a pull request). For each missing pack, give its install command: `/plugin install stn-<pack>@santana-sdd-kit`.

Next steps: merge the pull request, so that new branches start from the setup; add project rules with `/stn:new-rule`; and start a feature with `/stn:discuss` or `/stn:craft`. Claude Code's own `/init` describes the codebase in `CLAUDE.md`: it complements this setup.
