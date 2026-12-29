# Documenting existing code

How to document a capability that the code already has and that no feature documents. stn:document does it for a feature the user names, and stn:fix and stn:hotfix for the capability a bug is in (`fixes.md`). The result is a documented feature named by its slug, with no number (`project-layout.md`), in the folder the skill names.

## Scope

- One feature per folder: one capability as its users or callers see it, such as the todo API or the password reset. Its code is what that capability needs and no other feature owns: entry points, domain logic, persistence, configuration and tests.
- Find that code as `code-search.md` says, starting from its entry points, and follow it as deep as the capability goes. Code that other features share, such as a logger or an HTTP client, is a dependency: name it, and do not document it.
- When the boundaries are unclear, or the request covers several capabilities, propose the features, each with its slug and its scope in one line, and ask the user before writing.

## Describe, do not change

- Describe what the code does today, as its code and its tests show it, not what it should do.
- Never change the code. A bug or a gap you notice goes in the warnings of the README, for the user to fix with stn:fix.
- State as fact only what the code shows. When the reason behind it is recorded, in a comment, a commit message or another document, cite it. When it is not, write the reason you infer, marked `(inferred)`.
- What only the user can settle, such as whether a behavior is intended, goes in an `Open questions` section at the end of `functional-spec.md`.

## The documents

The five documents of a feature folder (`project-layout.md`), from `${CLAUDE_PLUGIN_ROOT}/skills/plan/templates/`, in English (`principles.md`):

- **`functional-spec.md`**:
  - the problem the feature solves and its goal, as its code, its documents and its history show them;
  - in scope, what it does; out of scope, what a reader could expect that it does not do;
  - success metrics only when the project measures them;
  - user stories for each kind of user or caller, with acceptance criteria in Given/When/Then that its code and its tests confirm;
  - every business rule (`BR-n`) and edge case (`EC-n`) the code handles, such as validations, limits, defaults and errors;
  - its external dependencies, the risks the code shows, and the user experience: requests and responses, screens, messages and errors.
- **`technical-spec.md`**:
  - the executive summary, the architecture and the flow through the components, and the infrastructure it uses;
  - the design decisions visible in the code (`DD-n`), each with its reason or `(inferred)`;
  - the data model as it is;
  - under "Component changes", the components and the files that implement it, as they are;
  - the tests that cover it and what they leave out, its security and its performance as they are, and the metrics it emits.
- **`tasks.json`** (`tasks-json.md`):
  - `TASK-001`, `Document the existing <title>`, completed, in layer 1. Its files are the five documents, its references every id of the specs, and its criteria `AC-1: the documents describe the code at <short sha>` and `GATE: stn-tasks check passes`.
  - The three review tasks, to do: they run the next time the feature changes.
  - Run `stn-tasks sync`, then `stn-tasks check` with both specs.
- **`progress.md`**: `TASK-001`, with the documents written, the code read, and the result of `stn-tasks check`. There is no other gate: no code changed.
- **`README.md`**:
  - the status line the skill gives, and what the feature does;
  - before and after: `none` and `these documents`, since its behavior did not change;
  - under "Affected files", the files that implement it, by component, so that a search finds the feature from its code;
  - its metrics and its key design decisions;
  - under "Test coverage", the tests that cover it, and `not measured: stn:test measures it the next time the feature changes`;
  - under "Review", `not reviewed`, and the warnings noticed while documenting, each with `path:line`;
  - under "Sources", the commit the documents describe, and the other documents read.

Format the documents (`principles.md`, Formatting), and commit them on their own: `docs(<slug>): document the existing feature`.
