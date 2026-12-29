# TypeScript

For the TypeScript and JavaScript code of a component. The stn-ts skills read the section they need.

## Implement

- Follow the `tsconfig.json` of the component. New code compiles with no error under its flags, `strict` among them, and never loosens them.
  - No `any`, no `@ts-ignore` and no `eslint-disable` without the user's approval and a comment with the reason.
  - For a known gap, use `@ts-expect-error` with a reason: it fails once the gap closes.
- Values from outside are `unknown` until a schema checks them, with the library the project uses (Zod, Valibot, ArkType, class-validator). That covers request bodies, query strings, environment variables, files, and the responses of other services.
  - Never cast them with `as`.
  - Type the result from the schema (`z.infer<typeof Todo>`) instead of declaring it twice.
- A closed set of cases is a union with a discriminant (`{ kind: "ok"; ... } | { kind: "error"; ... }`). Handle it in a `switch` that ends with a `never` check, so that the compiler flags a new case.
- Data that does not change is `readonly`. Use `as const` objects instead of `enum`, which Node.js type stripping rejects (`node.md`), unless the project uses enums.
- Modules follow the system `package.json` declares (`"type": "module"` for ES modules). With `module: nodenext`, relative imports end in `.js`, or in `.ts` with `rewriteRelativeImportExtensions`. Type-only imports use `import type`, which `verbatimModuleSyntax` requires.
- Errors:
  - Throw `Error`, or a subclass, with a message that says what failed, without secrets, and with the cause passed on (`new Error("...", { cause: error })`). Never throw strings.
  - A `catch (error)` receives `unknown`: narrow it before using it. Never leave a `catch` empty.
- Promises:
  - Every promise is awaited, returned, or handed to code that handles its rejection. A floating promise loses its error, and an unhandled rejection stops the process.
  - Independent work runs in `Promise.all`, with a bound on how many run at once for large inputs.
- Never block the event loop. No synchronous file, crypto or process calls (`readFileSync`, `pbkdf2Sync`, `execSync`) on request paths, and no long CPU work in a handler.
- Every outbound call has a timeout: `fetch(url, { signal: AbortSignal.timeout(5000) })`, or the client's own option.
- Logging:
  - Use the project's logger (pino, winston, or the framework's), configured once, with constant messages and the values as fields (`log.info({ todo_id: id }, "todo created")`). No `console.log` in a service that has a logger.
  - Never log secrets, tokens, API keys, passwords, personal data or whole bodies.
- Configuration:
  - Read `process.env` once at startup, into a typed object checked by a schema. Fail the start with a clear message when a setting is invalid. Secrets have no defaults.
  - Business code receives its settings: it never reads `process.env`.
  - The listen address and port are configurable.

## Test

- Use the runner the project uses: Vitest, Jest or `node --test`. Test names say what they expect: one behavior per test, and `it.each` or `test.each` for the cases of one behavior.
- Test doubles stay at the boundaries of the system.
  - Prefer fakes passed in through parameters, constructors or factories, or the runner's mock functions (`vi.fn`, `jest.fn`, `mock.fn`).
  - Mock a whole module (`vi.mock`, `jest.mock`) only when the code cannot receive it as a parameter.
  - Restore what a test changes (`vi.restoreAllMocks`, `vi.unstubAllEnvs`), unless the configuration does.
- Time comes from fake timers (`vi.useFakeTimers`, `jest.useFakeTimers`, `mock.timers`) or an injected clock, never from real waits.
- Tests share no mutable state: each test builds what it needs.

## Versions

Use no feature newer than the TypeScript version the project pins, and no `target` or `lib` newer than its Node.js version supports.

| TypeScript | What it changes |
|---|---|
| 5.7 | `rewriteRelativeImportExtensions`; the `es2024` target |
| 5.8 | `erasableSyntaxOnly`; `module: node18` |
| 5.9 | `import defer`; `module: node20` |
| 6.0 | The last compiler written in TypeScript. `strict` is on by default, and `types` is empty, so the Node.js globals need `"types": ["node"]`; without it, `Cannot find name 'process'`. Deprecated options are errors that `"ignoreDeprecations": "6.0"` silences: `baseUrl` (TS5101), and `moduleResolution: node10` and `target: es5` (TS5107), among others. |
| 7.0 | The native compiler, much faster, with `--checkers <n>` for parallel checking. The options that 6.0 deprecated are removed, and `ignoreDeprecations` no longer silences them: `Option 'baseUrl' has been removed` (TS5102), to be replaced by `"paths": {"*": ["./*"]}`, and TS5108 for the others. No JavaScript API. |
| 7.1 | A new JavaScript API, in `typescript/sync` and `typescript/async`. |

TypeScript 7 has none of the JavaScript API that TypeScript 6 has: `require("typescript")` gives only its version. Tools that load the compiler need TypeScript 6 installed beside it, such as typescript-eslint, ts-jest, ts-node, ts-loader and vue-tsc. Each fails in its own way:
- typescript-eslint stops with `typescript-eslint does not support TS 7.0`;
- vue-tsc stops with `ERR_PACKAGE_PATH_NOT_EXPORTED` on `./lib/tsc`;
- npm refuses to install typescript-eslint next to TypeScript 7, with `ERESOLVE`.

A project on TypeScript 7 already runs these tools some way: follow it. Report such an error rather than changing versions.
