---
name: test
description: TypeScript adapter for stn:test. It runs the unit, integration and end-to-end tests of a TypeScript or JavaScript component with Vitest, Jest or the Node.js test runner, stresses its concurrent code, and measures the coverage of the whole component and of the changed files. Use when an stn skill asks for the test adapter of a TypeScript or JavaScript component.
argument-hint: <component path> <base> <changed files> <layer>
user-invocable: false
---

# TypeScript: test

Inputs: $ARGUMENTS. They are the component path (the repository root when empty), the base branch, the changed files and the layer.

Run every command from the component's directory, through its package manager, as `${CLAUDE_PLUGIN_ROOT}/references/package-managers.md` says. Below, `<exec>` runs a tool of the project, such as `npx --no --`.

Keep the logs and reports in a temporary directory outside the repository: `mktemp -d "${TMPDIR:-/tmp}/stn.XXXXXX"`, since a bare `mktemp -d` ignores `TMPDIR` on macOS. Shell variables do not survive between commands: note the directory and use its path.

## 1. Prepare

1. The dependencies are installed from the lockfile, and `node --version` satisfies the project's version (`package-managers.md`).
2. Find the runner, and how the project calls it: the `test` script of `package.json`, and the configuration it uses. That is `vitest.config.ts`, the `test` block of `vite.config.ts`, `jest.config.ts` or the `jest` field of `package.json`.
   - Run it the way the script does, with its options and files: for example `node --experimental-vm-modules` before Jest in an ES module project.
   - A second configuration for the end-to-end tests (`vitest.config.e2e.ts`, `test/jest-e2e.json`) runs too.
   - Never run a runner in watch mode.
3. Check the coverage tool:
   - Vitest needs `@vitest/coverage-v8` or `@vitest/coverage-istanbul`, at the version of `vitest`. When it is missing, Vitest offers to install it: never accept. Report the coverage as not measured, with the command that would add it, such as `npm install --save-dev @vitest/coverage-v8@<vitest version>`.
   - Jest and `node --test` measure coverage themselves.

   Its exclusions should include those of the `Coverage exclusions` section of `PATTERNS.md`, and `stn-coverage` applies them again.
4. Find the tests that need services: Testcontainers, a compose file, emulators, or a configuration or script of their own, such as `test:integration`. Run them in layer 1 when the services run locally and are available, and in layer 2 against the real infrastructure. Report the ones you could not run.
5. `<sources>` stands for the folders of the component's code, from the `include` or `rootDir` of its `tsconfig.json`, usually `src`.

## 2. Run the tests

With Vitest:

```sh
<exec> vitest run --reporter=default --reporter=junit --outputFile.junit=<tmp>/junit.xml \
  --coverage --coverage.reporter=lcov --coverage.reportsDirectory=<tmp>/coverage > <tmp>/vitest.txt 2>&1
stn-tests <tmp>/junit.xml
```

Without a `coverage.include` in its configuration, Vitest leaves out the files that no test imports, and the coverage of the component looks higher than it is. Add `--coverage.include='<sources>/**'`.

With Jest:

```sh
<exec> jest --ci --json --outputFile=<tmp>/jest.json \
  --coverage --coverageReporters=lcov --coverageDirectory=<tmp>/coverage > <tmp>/jest.txt 2>&1
stn-tests <tmp>/jest.json
```

Without a `collectCoverageFrom` in its configuration, Jest leaves out the files that no test imports: add `--collectCoverageFrom='<sources>/**/*.{ts,tsx}'`.

With the Node.js test runner (`${CLAUDE_PLUGIN_ROOT}/references/node.md`):

```sh
node --test --experimental-test-coverage \
  --test-reporter=spec --test-reporter-destination=stdout \
  --test-reporter=junit --test-reporter-destination=<tmp>/junit.xml \
  --test-reporter=lcov --test-reporter-destination=<tmp>/lcov.info \
  <the files the test script names> > <tmp>/node-test.txt 2>&1
stn-tests <tmp>/junit.xml
```

Its coverage reports only the files the tests load. List the files of `<sources>` that `stn-coverage --list` does not show, and say in the result that the coverage of the component leaves them out.

Then, whatever the runner:

- Never add `--bail`, `-t`, `--testNamePattern`, `--test-name-pattern` or a file filter to this run: they leave tests out. A `.only` in a test file does the same: report it as a failure.
- `stn-tests` prints the tests run, passed, failed and skipped, and the start of each failure.
  - A test file that fails to load, such as one that does not compile, is a failure: a failed test named after the file with Vitest and `node --test`, a failed test file with Jest.
  - A run that fails before its tests, such as one with a broken configuration, fails the gate: report the first error of the log.
- Report the warnings of the log that point at the component's code: a `DeprecationWarning`, a `MaxListenersExceededWarning`, React's `act(...)` warnings, and errors outside any test. Vitest fails a run that had unhandled errors, even when every test passed.

Then stress the code that runs concurrently. Node.js runs JavaScript on one thread, so memory races cannot happen. Requests still interleave at every `await`, and a check made before an `await` can be stale after it. No tool detects that, so this run is the race check. Run each test that exercises concurrent calls, or state kept across `await`s, 20 times:

```sh
for i in $(seq 20); do <exec> vitest run <file> -t '^<full name>$' \
  --reporter=junit --outputFile.junit=<tmp>/stress.xml > /dev/null 2>&1 || break; done
stn-tests <tmp>/stress.xml
```

- Name each test by its full name, anchored, so that the pattern matches no other test:
  - Vitest joins the names of its `describe` blocks and its own with ` > `, as in `-t '^TodoStore > gives each todo the next id$'`;
  - Jest joins them with spaces. Loop over `<exec> jest <file> --ci -t '^TodoStore gives each todo the next id$' --json --outputFile=<tmp>/stress.json`;
  - `node --test` matches the test's own name or its full name, joined with spaces. Loop over `node --test --test-name-pattern='<pattern>' --test-reporter=junit --test-reporter-destination=<tmp>/stress.xml <file>`.
- Then check that the last run passed as many tests as you named: Vitest and Jest count the other tests of the file as skipped.

## 3. Measure the coverage

From the repository root:

```sh
git diff --name-only --diff-filter=d origin/<base>...HEAD -- \
  ':(glob)<component>/<sources>/**/*.ts' ':(glob)<component>/<sources>/**/*.tsx' \
  ':(exclude,glob)**/*.test.*' ':(exclude,glob)**/*.spec.*' ':(exclude,glob)**/__tests__/**' ':(exclude,glob)**/*.d.ts' \
  | stn-coverage <tmp>/<the LCOV report> --root <component> --changed - --exclude '<glob>' ...
```

- The LCOV report is `<tmp>/coverage/lcov.info` from Vitest and Jest, and `<tmp>/lcov.info` from `node --test`.
- For a component at the root, drop `<component>/` from the pathspecs. Add pathspecs for `*.js`, `*.mts`, `*.vue` or `*.svelte` when the component has such sources.
- The paths of the report are relative to the component's directory, which `--root` names. `stn-coverage` counts lines, and fails when either measure is below 90%. Add `--list` to see the least covered files.
- A changed file with no executable code, such as one that only declares types, may be missing from the report: pass it with `--no-code`. Any other changed file the report lacks is one that no test loads. The include options above add it for Vitest and Jest.

## 4. Count the new tests

New tests are the tests the branch adds, plus the cases it adds to `each` tables. Count the tests with the command below, and the cases from the same diff:

```sh
git diff origin/<base>...HEAD -- '*.ts' '*.tsx' '*.mts' '*.cts' '*.js' '*.jsx' '*.mjs' '*.cjs' \
  | grep -cE '^\+\s*(it|test)(\.(each|for|concurrent|sequential|fails))*\s*[(`]'
```

## Result

- The commands run, and the totals from `stn-tests`.
- The race check: the stress runs and their result. Node.js has no race detector.
- The coverage of the whole component and of the changed files from `stn-coverage`, and the exclusions applied. With the Node.js test runner, also the source files missing from its report.
- For each failure, the test and the start of its output.
- The tests that need services and did not run, and why.

Remove the temporary directory when the caller has what it needs.
