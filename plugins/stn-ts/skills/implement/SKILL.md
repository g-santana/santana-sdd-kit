---
name: implement
description: TypeScript conventions for stn:plan and stn:implement, covering layout, types, errors, async code, logging, configuration, data access, dependencies and tests in TypeScript and JavaScript components on Node.js, with Express, NestJS, React, Vue or Svelte when they use them. Use when an stn skill asks for the implement adapter of a TypeScript or JavaScript component.
argument-hint: <component path>
user-invocable: false
---

# TypeScript: implement

Component: $ARGUMENTS (the repository root when empty).

These are the defaults for TypeScript and JavaScript code. The component's own code and the project rules come first: where the component already does something one way, do it that way, and never add a second library for something it already does.

## 1. Learn the component

1. Find its package manager and Node.js version with `${CLAUDE_PLUGIN_ROOT}/references/package-managers.md`. Install its dependencies from the lockfile when `node_modules` is missing. Use no feature newer than the versions it pins: the Versions sections of `node.md` and `typescript.md`, in the same folder.
2. Note its libraries from `package.json`: the framework, validation, logging, data access, HTTP clients and the test runner. Read `${CLAUDE_PLUGIN_ROOT}/references/typescript.md`.
   - When the component uses Express, NestJS, React, Vue or Svelte, also read the Implement and Test sections of `express.md`, `nestjs.md`, `react.md`, `vue.md` or `svelte.md`, in the same folder. They say what changed in the current major versions.
3. Read the modules next to the change and their tests, to learn the local style: folders, naming, error handling, logging, and how dependencies are passed in. Note the checks that new code must pass:
   - the flags of `tsconfig.json`, such as `strict`, `noUncheckedIndexedAccess`, `exactOptionalPropertyTypes` and `verbatimModuleSyntax`;
   - the linter and the formatter, with their configuration: ESLint (`eslint.config.js`), Oxlint (`.oxlintrc.json`), Biome (`biome.json`), Prettier (`.prettierrc`);
   - the scripts of `package.json`, such as `typecheck`, `lint`, `format`, `test` and `build`.

## 2. Conventions

### Layout and design

- Code lives in `src/`, in folders by domain (`src/todos/`, `src/auth/`). Tests go where the project keeps them: next to the code (`store.test.ts`), or in `test/`. Never name a module `utils`, `helpers`, `common` or `misc`.
- Dependencies come in through parameters, constructors or factories (`createApp({ store, log })`), so that tests build a module the way production does. No mutable state at module level.
- A module exports what other modules use and nothing more. Add no barrel file (an `index.ts` that re-exports a folder) unless the project has them.

### Types, errors, async code, logging and configuration

Follow the Implement section of `typescript.md`.

### HTTP clients

- Create one client per application, at startup, and close it at shutdown. Give every request a timeout: `fetch` waits as long as the server takes unless it gets a signal (`AbortSignal.timeout(ms)`).

### Data access

- Use the project's data library (Prisma, Drizzle, TypeORM, Kysely, Knex, or the database driver) and its migration tool. A schema change comes with its migration.
- Queries take parameters, never values put into SQL with template strings or `+`. Raw queries use the library's tagged or parameterized form, such as Prisma's `$queryRaw` tagged template, not `$queryRawUnsafe`.
- Load what the code uses: no N+1 queries, and paginate large results. A transaction covers one unit of work.

### Dependencies

- Node.js and the framework come first. `fetch`, `node:crypto`, `node:test`, `structuredClone` and `AbortSignal.timeout` need no package. A new dependency needs a reason in the technical spec.
- Add it with the project's manager, at its latest stable release, as a dev dependency when only tests or tools use it. Commit the lockfile with the code (`package-managers.md`).

## 3. Tests

- Use the project's runner, with the conventions of the Test section of `typescript.md` and of the framework reference.
- Test endpoints through the application that the factory builds, without a network, with Supertest or the framework's test support.
- Test code that serves requests concurrently, or keeps state across `await`s, with many calls at once (`await Promise.all(...)`). Assert the invariants an interleaving would break.
- Give code with timeouts or retries fake timers or an injected clock.
- Tests that need external services use the project's containers or emulators, such as Testcontainers or a compose file. Keep them apart when the project runs them apart.

## Result

The conventions that apply to the component, in a few lines:
- its package manager, its Node.js and TypeScript versions, and the command that runs its tests;
- the framework and libraries it uses;
- the checks its code must pass;
- where its code departs from the defaults above. Its way wins.
