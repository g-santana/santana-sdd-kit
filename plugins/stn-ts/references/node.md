# Node.js

For the runtime of a component. The stn-ts skills read the section they need.

## Versions

Status on 2026-12-23. Production runs an LTS line: an odd line is supported for six months only.

| Line | Status | End of life |
|---|---|---|
| 20 | end of life | 2026-04-30 |
| 22 | maintenance LTS | 2027-04-30 |
| 24 | maintenance LTS | 2028-04-30 |
| 25 | end of life | 2026-06-01 |
| 26 | active LTS, since 2026-10-28 | 2029-04-30 |

A component on a line past its end of life gets no security fixes: report it as a warning.

## Running TypeScript

Node.js runs `.ts` files by stripping their types, by default since 22.18 and 23.6. It only strips:

- Syntax that needs generated code fails with `ERR_UNSUPPORTED_TYPESCRIPT_SYNTAX`: `enum`, namespaces with code, parameter properties (`constructor(private readonly store: Store)`), `import x = require()` and `export =`. Decorators do not parse.
  - `--experimental-transform-types`, which generated that code, is gone in Node.js 26: `bad option`.
  - The compiler option `erasableSyntaxOnly` (TypeScript 5.8 and newer) makes `tsc` reject the same syntax.
- Relative imports name the file with its extension, `import { x } from "./dep.ts"`, or fail with `ERR_MODULE_NOT_FOUND`. `tsc` accepts them with `allowImportingTsExtensions` and `noEmit`. It also accepts them with `rewriteRelativeImportExtensions`, which rewrites them to `.js` in its output.
- It checks no types, resolves no `paths` aliases, runs no `.tsx`, and strips no file under `node_modules`. A component that runs its `.ts` files directly still type-checks with `tsc --noEmit`.

## Test runner

`node --test` runs the files it is given, or by default the test files it finds, such as `*.test.ts` files and the files under `test/`.

- Several reporters run at once, each paired in order with its destination: `--test-reporter=spec --test-reporter-destination=stdout --test-reporter=junit --test-reporter-destination=<file>`.
- `--experimental-test-coverage` measures coverage, and the `lcov` reporter writes it. Test files and `node_modules` are left out.
- The coverage reports only the files the tests load. A source file that no test imports is missing from the report, even with `--test-coverage-include`.
- A test file that fails to load counts as a failed test named after the file.
- `--test-name-pattern=<regex>` runs the tests whose name matches. It matches each test's own name, or its full name: the names of its `describe` blocks and its own, joined with spaces.
- `mock.timers`, from `node:test`, fakes the timers.
