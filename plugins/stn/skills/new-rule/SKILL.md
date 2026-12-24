---
name: new-rule
description: Add a development rule or design pattern, either to the project, in its PATTERNS.md, or as a global rule for every project, in ~/.claude/rules/. The user says which one, and it asks when they do not.
argument-hint: <rule> [project | global]
disable-model-invocation: true
---

# New rule

Rule: $ARGUMENTS

Follow `${CLAUDE_PLUGIN_ROOT}/references/principles.md`, and for a project rule `${CLAUDE_PLUGIN_ROOT}/references/git-flow.md`.

## 1. Project or global

The user decides where the rule applies, and says it in the request:

- **Project**: "project", "local", "this project" or "PATTERNS.md" (projeto, local, neste projeto). The rule goes in the project's `PATTERNS.md`.
- **Global**: "global", "every project" or "any project" (global, todos os projetos, qualquer projeto, independente do projeto). The rule goes in the user's global rules, which Claude Code loads in every project.

When the request does not say, ask which one, and change nothing until the user answers. Never decide it from what the rule says.

## 2. Write it

- One rule per item, imperative, specific and checkable: "Wrap the errors a function returns with `%w`", not "handle errors well". A request with several rules gives several items.
- In English (`principles.md`), keeping the user's intent. When the wording would need a guess, ask.
- Its scope, when it is narrower than the project or every project: a component of the `Stack`, some paths, or a language.
- Its reason, in a few words, when it is not obvious: a rule with its reason is easier to apply well, and to change later.
- A pattern that is easier to show than to tell gets a short example, in a fenced code block.

## 3. Check it against the rules in force

Read the rules that apply where the new one will:

- for a project rule: `PATTERNS.md`, `CLAUDE.md` or `.claude/CLAUDE.md` with the files they import, and `.claude/rules/`;
- for a global rule: the files in the global rules folder (section 4), and `~/.claude/CLAUDE.md`.

Then:

- **The same rule exists**: say where, and stop. When the new wording is sharper, offer to replace the old one.
- **It conflicts with a rule**: show both, and ask which one stays. Never leave two rules that contradict each other.
- **Code or decisions go against it**: search the design decisions of the features (`DD-n` in `features/`) for choices the rule contradicts, and name them, with the code they shaped. The rule applies from now on: changing that code is a separate decision.
- **It overrides a rule of a wider scope**, such as a global rule or a default of this kit: that is how precedence works (`principles.md`). Say which one it overrides.

## 4. Save it

### A project rule

1. **The branch**: `master`, `develop` and `release/*` take no direct commits. On one of them, first create a `chore/rules-<topic>` branch from `origin/develop`, as `git-flow.md` says (Branch names), and check that you are on it: more rules can go on it before its pull request. On any other branch, the rule goes on that branch.
2. **The file**: when `PATTERNS.md` has uncommitted changes, ask before going on, since its commit would take them along. When it does not exist, create it with a `# Patterns` heading and a `## Rules` section; stn:init adds the rest.
3. **The rule**: a list item under `## Rules`, in place of the placeholder comment when the section has no rule yet. Once the section has many rules, group them under `### <topic>` headings, such as `Architecture`, `Errors`, `Logging` and `Tests`. A rule for one component or some paths starts with them: "In `services/api`: ...".
4. **The commit**: format the file (`principles.md`, Formatting), and commit it alone: `docs(rules): <the rule, in short>`.
5. **The import**: when neither `CLAUDE.md` nor `.claude/CLAUDE.md` has an `@PATTERNS.md` line, the rules of `PATTERNS.md` apply only in the skills of this kit. Say so, and offer to add it (`${CLAUDE_PLUGIN_ROOT}/references/project-layout.md`, PATTERNS.md).

### A global rule

The global rules folder is `~/.claude/rules/`, or `$CLAUDE_CONFIG_DIR/rules/` when that variable is set. Claude Code loads every `.md` file in it, in every project.

1. **The file**: add the rule to the file of its topic and scope, or create one with a `# <Topic>` heading.
   - A rule for some files only, such as those of one language, goes in a file whose front matter lists them, so that it loads only when Claude works on those files. For example, `~/.claude/rules/go.md`:

     ```markdown
     ---
     paths:
       - "**/*.go"
     ---

     # Go

     - Wrap the errors a function returns with `%w`.
     ```

   - Any other rule goes in the file of its topic, named after it, such as `~/.claude/rules/testing.md`.
2. **The rule**: a list item. Change nothing else in the file.
3. **No commit**: the folder is not part of any project.

## 5. Report

Report the rule as written, the file it is in, the rules it replaced or overrides, and, for a project rule, its commit and branch. Claude Code loads rules when a session starts: follow the new rule from now on in this session.
