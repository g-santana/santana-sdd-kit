---
name: review
description: TypeScript adapter for stn:inspect. It gives the TypeScript and JavaScript checks of the code, performance and security reviews, and audits the component's dependencies for known vulnerabilities. Use when an stn skill asks for the review adapter of a TypeScript or JavaScript component.
argument-hint: <component path> <base> <changed files> <perspective>
user-invocable: false
---

# TypeScript: review

Inputs: $ARGUMENTS. They are the component path (the repository root when empty), the base branch, the changed files and the perspective. Change nothing: report what you find, with `path:line`.

Run commands from the component's directory, through its package manager, as `${CLAUDE_PLUGIN_ROOT}/references/package-managers.md` says.

Apply the items of the perspective to the changed code. When the component uses Express, NestJS, React, Vue or Svelte, also apply the Review section of `${CLAUDE_PLUGIN_ROOT}/references/express.md`, `nestjs.md`, `react.md`, `vue.md` or `svelte.md`, in the same folder. Each item says what goes wrong: that decides whether it is a finding.

## Code

- A promise that nothing awaits, returns or catches: its rejection is lost, or stops the process. The same goes for an `async` function whose result the caller ignores, such as in `array.forEach(async ...)` or as an event listener.
- An error swallowed: an empty `catch`, a `.catch(() => {})`, or a handler that only logs where the caller needs to know. An error rethrown as another without its `cause`. A thrown value that is not an `Error`.
- Data from outside used without a schema check: an `as` cast, `JSON.parse(...) as T`, `any`, or a non-null assertion (`!`) on a value that can be missing.
- `@ts-ignore`, `@ts-expect-error`, `eslint-disable` or `any` without a comment that gives the reason.
- `==` or `!=` between values of different types, or a truthiness check that treats `0` and `""` as missing.
- A stream, socket or `EventEmitter` without an `error` listener: its first error stops the process.
- State at module level that requests change. A check made before an `await` that the code relies on after it, while another request can change what it checked.
- A feature newer than the component's TypeScript or Node.js version (the Versions sections of `typescript.md` and `node.md`). Syntax that Node.js cannot strip, in a component that runs its `.ts` files.
- Tests that wait with real timers, depend on the order they run in, share state, leave mocks or environment variables changed, or carry `.only`.

## Performance

- A synchronous call on a request path: `readFileSync`, `execSync`, `pbkdf2Sync`, `scryptSync`, the `zlib` `*Sync` functions, or a CPU-bound loop over large input. It holds up every request of the process.
- Independent `await`s in sequence, in a loop, where `Promise.all` runs them together. Or `Promise.all` over a large or unbounded list, with no limit on how many run at once: it floods a database or another service.
- A client, a connection pool or a database client, such as `new PrismaClient()`, created per request instead of once.
- Queries in a loop (N+1), whole tables loaded into memory, or results without pagination.
- A cache or a map at module level that only grows. Listeners added per request and never removed (`MaxListenersExceededWarning`).
- A large body read into memory where it can be streamed, or `JSON.stringify` of a large object on every request.
- In a front end: a large library imported whole, or a bundle without code splitting.
- When the feature has performance criteria, run the project's benchmarks, or time the code path in a test, and report the times.

## Security

First, audit the dependencies:

- Run the manager's audit:
  - npm: `npm audit --omit=dev`;
  - pnpm: `pnpm audit --prod`;
  - Yarn 2 and newer: `yarn npm audit --environment production`;
  - Yarn 1: `yarn audit --groups dependencies`.

  Then run it again without the production filter, for the tools.
- Run `osv-scanner scan source -r <component>` when OSV-Scanner is installed. It reads the lockfile.
- A vulnerability is a finding in a package the feature adds, upgrades or calls, and a warning in any other.
- The audits need the network. When they are offline or not installed, list the production dependencies (`npm ls --omit=dev --depth=0`, or the manager's equivalent). Report the audit as not run, with what would add it.

When the project's CI runs CodeQL or Semgrep, or its ESLint applies security rules, run them on the changed code.

Then check the code for:

- SQL built with template strings or `+` and passed to a query: SQL injection. Examples are `` query(`... ${id}`) ``, Prisma's `$queryRawUnsafe` and `$executeRawUnsafe`, or Knex's `raw` with values in the string. Queries take parameters, and identifiers come from an allow list.
- `child_process.exec` or `execSync` with input in the command, or `spawn` with `shell: true`: command injection. Use `execFile` or `spawn`, with the arguments as a list.
- `eval`, `new Function`, `vm.runIn*`, or a template compiled from input: code injection.
- Prototype pollution: objects from input merged into others without blocking `__proto__`, `constructor` and `prototype`. That happens with `Object.assign`, a spread into defaults, lodash's `merge`, or `set` with a path from input. Parse the input with a schema, or use `Map` and `Object.create(null)`.
- A path from input joined without confinement: path traversal. Resolve it with `path.resolve(base, input)`, and check that the result starts with `base` followed by `path.sep`.
- An outbound request to a URL from input without an allow list (server-side request forgery), or without a timeout.
- A regular expression with nested quantifiers, such as `(a+)+`, run on input. It can take exponential time (ReDoS).
- `Math.random` for tokens, keys, ids or passwords, instead of `crypto.randomBytes` or `crypto.randomUUID`.
- Secrets compared with `===` instead of `crypto.timingSafeEqual`: the time of the comparison reveals them. `timingSafeEqual` throws when the lengths differ, so compare digests of equal length, such as SHA-256.
- Passwords stored with a plain hash instead of a password hasher: `crypto.scrypt`, Argon2 or bcrypt.
- TLS checks turned off: `rejectUnauthorized: false`, or `NODE_TLS_REJECT_UNAUTHORIZED=0`.
- A JWT read with `decode` instead of `verify`, or verified without a fixed list of algorithms.
- A redirect to a URL from input, as in `res.redirect(req.query.next)`, without an allow list: an open redirect.
- Secrets in the code, in default settings, in logs, or in variables that reach the browser (`VITE_`, `PUBLIC_`).
- In a front end, HTML from data inserted without a sanitizer: `innerHTML`, `dangerouslySetInnerHTML`, `v-html`, `{@html}`.

## Result

For each item found: `path:line`, the problem, what can go wrong, and the fix. Then the commands run with their results, and the checks not run with the reason.
