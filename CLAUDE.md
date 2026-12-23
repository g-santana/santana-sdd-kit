# santana-sdd-kit

A Claude Code plugin marketplace. Its deliverables are skills (Markdown), manifests and schemas (JSON) and small helper scripts; there is no application to build.

## Layout

- `.claude-plugin/marketplace.json`: the catalog of the plugins in this repository.
- `plugins/stn/`: the core, language-agnostic SDD workflow. Its skills are invoked as `/stn:<skill>`.
  - `skills/<name>/SKILL.md`: one folder per skill, with the files only that skill needs next to it.
  - `references/`: the conventions every skill relies on. They are the single source of truth: skills link to them and never restate them.
  - `schemas/`: JSON Schemas of the files the skills produce, with a valid example of each.
  - `bin/`: deterministic helpers, on the Bash `PATH` while the plugin is enabled. Python 3, standard library only.
- `plugins/stn-<pack>/`: language packs, the adapters described in `plugins/stn/references/adapters.md`.
- `tests/`: tests of the helpers in `bin/`, with `unittest` from the standard library. They are not part of any plugin.

## Writing skills

- Everything in English: file names, skill names, instructions and examples. Skills must understand English and Portuguese input and reply in the language the user writes in.
- `description`: what the skill does and when to use it, in one or two sentences. Add Portuguese trigger phrases when the skill can be triggered by plain text. Give an `argument-hint` to skills that take input.
- Set `disable-model-invocation: true` on skills that only the user starts. Leave it off for skills that other skills invoke through the Skill tool, such as the workflow steps stn:craft runs.
- Write imperative, specific instructions: inputs, steps, outputs, exit criteria, and what to do when something fails.
- Keep `SKILL.md` well under 500 lines. Move details to files read on demand, and deterministic logic to `bin/`.
- Link shared conventions as `${CLAUDE_PLUGIN_ROOT}/references/<file>.md`, and the skill's own files as `${CLAUDE_SKILL_DIR}/<file>`.

## Versioning

- SemVer. The `version` in each plugin's `plugin.json` is the only version field: installed copies update when it changes. Do not set `version` in the `marketplace.json` entries.
- A release bumps the version of every plugin it changes, and records the changes in `CHANGELOG.md`.

## Before proposing a change

- `claude plugin validate .` passes.
- Every JSON file parses, and each example in `schemas/` validates against its schema.
- The helper tests pass: `python3 -m unittest discover -s tests`. A change to a helper comes with tests of its own.
- Changed skills were tried in a session started with `claude --plugin-dir ./plugins`.

## Git

This repository follows the git flow the kit teaches (`plugins/stn/references/git-flow.md`): branches from `develop`, pull requests into `develop`, releases through `release/X.Y.Z` into `master`.

Every commit is signed: the repository accepts only signed commits.
