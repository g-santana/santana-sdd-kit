---
name: test
description: Go adapter for stn:test. It runs the unit, integration, end-to-end and race tests of a Go component, and measures the coverage of the whole component and of the changed files. Use when an stn skill asks for the test adapter of a Go component.
argument-hint: <component path> <base> <changed files> <layer>
user-invocable: false
---

# Go: test

Inputs: $ARGUMENTS. They are the component path (the repository root when empty), the base branch, the changed files and the layer.

Run the `go` commands from the component directory, the one with its `go.mod`. Keep the reports in a temporary directory outside the repository: `mktemp -d "${TMPDIR:-/tmp}/stn.XXXXXX"`, since a bare `mktemp -d` ignores `TMPDIR` on macOS. Shell variables do not survive between commands: note the directory and use its path.

## 1. Prepare

1. `go version` must be at least the `go` line of `go.mod`, and its `toolchain` line if there is one. When it is older and the right toolchain cannot be downloaded, stop and report the version needed. Never lower the `go` line.
2. Find the tests behind build tags: `grep -rhE '^//go:build' --include='*_test.go' . | sort -u`. Tags such as `integration` or `e2e` mark tests that need services. Run them in layer 1 when the services run locally (containers, emulators) and are available, and in layer 2 against the real infrastructure. Report the ones you could not run.
3. The coverage exclusions are the globs in the `Coverage exclusions` section of `PATTERNS.md`. Go has no configuration for them: `stn-coverage` applies them to the report.

## 2. Run the tests

```sh
go test -race -shuffle=on -count=1 -covermode=atomic -coverpkg=./... \
  -coverprofile="<tmp>/cover.out" -json ./... > "<tmp>/test.json"
stn-tests "<tmp>/test.json"
```

- `-race` turns on the race detector, `-shuffle=on` runs the tests in random order, and `-count=1` bypasses the test cache. `-coverpkg=./...` counts the coverage that each package's tests give the other packages. Never add `-short`.
- `stn-tests` prints the tests run, passed, failed and skipped. It shows the start of each failure's output, the data races, and the packages that failed to build. When you need a failure's whole output, read it in `test.json`.
- A failure that depends on the order prints the seed (`-test.shuffle <seed>`): rerun with `-shuffle=<seed>` to reproduce it.
- Tests behind a build tag run in a second pass with `-tags=<tag>`, writing `cover-<tag>.out` and `test-<tag>.json`.
- `-race` needs cgo. When it fails for lack of a C compiler, run without it, and report the race check as not run, with the reason.

Then stress the code that runs concurrently. For each test that exercises it, run `go test -race -count=20 -run '^TestName$' ./<package>`.

## 3. Measure the coverage

From the repository root:

```sh
git diff --name-only --diff-filter=d origin/<base>...HEAD -- '<component>/*.go' ':(exclude)<component>/*_test.go' \
  | stn-coverage <tmp>/cover*.out --root <component> --changed - --exclude '<glob>' ...
```

For a component at the root, the pathspecs are `'*.go' ':(exclude)*_test.go'`. The exclusion starts with the component path, like the first pathspec: git matches exclusions after the prefix the pathspecs share, so one without it excludes the wrong files. `stn-coverage` prints the coverage of the whole component and of the changed files. It counts statements, as `go tool cover` does, and fails when either measure is below 90%. Add `--list` to see the least covered files.

A changed file with no function has no statements, so the profile leaves it out and `stn-coverage` reports it as missing. Check that it only declares types, constants or variables, then pass it with `--no-code <file>`.

## 4. Count the new tests

New tests are the test functions the branch adds plus the cases it adds to table-driven tests. Count the functions with `git diff origin/<base>...HEAD -- '*_test.go' | grep -cE '^\+func (Test|Fuzz)'`, and the cases from the same diff.

## Result

- The commands run, and the totals from `stn-tests`.
- The race check: passed, the races found, or not run and why.
- The coverage of the whole component and of the changed files from `stn-coverage`, and the exclusions applied.
- For each failure, the test and the start of its output.
- The tests that need services and did not run, and why.

Remove the temporary directory when the caller has what it needs.
