---
name: test
description: Python adapter for stn:test. It runs the unit, integration and end-to-end tests of a Python component with pytest, stresses its concurrent code, and measures the coverage of the whole component and of the changed files. Use when an stn skill asks for the test adapter of a Python component.
argument-hint: <component path> <base> <changed files> <layer>
user-invocable: false
---

# Python: test

Inputs: $ARGUMENTS. They are the component path (the repository root when empty), the base branch, the changed files and the layer.

Run the commands from the component directory, through its environment as `${CLAUDE_PLUGIN_ROOT}/references/environments.md` says: `<run>` below is its runner, such as `pipenv run`. Keep the reports in a temporary directory outside the repository: `mktemp -d "${TMPDIR:-/tmp}/stn.XXXXXX"`, since a bare `mktemp -d` ignores `TMPDIR` on macOS. Shell variables do not survive between commands: note the directory and use its path.

## 1. Prepare

1. The environment exists, or create it from the lock (`environments.md`). Its interpreter (`<run> python --version`) must satisfy the component's Python version: when it does not and the right one is not installed, stop and report the version needed.
2. The runner is pytest when the environment has it (`<run> python -m pytest --version`), and pytest also runs `unittest` tests. A Django project on Django's own runner runs as `${CLAUDE_PLUGIN_ROOT}/references/django.md` says.
3. The coverage configuration: `[tool.coverage.*]` in `pyproject.toml`, `.coveragerc`, or `[coverage:*]` in `setup.cfg` or `tox.ini`.
   - Its `source` (or `source_pkgs`) names the component's packages, so that files no test imports are measured too. When it has none, pass them as `--cov=<package>`, one for each.
   - The exclusions of the `Coverage exclusions` section of `PATTERNS.md` are in its `omit`, or in `exclude_also` for code inside a file. `stn-coverage` applies the file globs again.
4. The tests that need services carry markers such as `integration` or `e2e`, and the configuration may leave them out (`-m "not integration"` in `addopts`). Run them in layer 1 when the services run locally (containers, emulators) and are available, and in layer 2 against the real infrastructure. Report the ones you could not run.

## 2. Run the tests

```sh
<run> python -m pytest --junitxml="<tmp>/junit.xml" --cov --cov-report=xml:"<tmp>/coverage.xml" \
  > "<tmp>/pytest.txt" 2>&1
stn-tests "<tmp>/junit.xml"
```

- `--cov` measures the `source` of the configuration, and `--cov-report=xml:` writes the Cobertura report that `stn-coverage` reads. Keep the options of the configuration, and never add `-x`, `-k` or `--lf`, which leave tests out.
- Without pytest-cov in the environment, run `<run> python -m coverage run -m pytest --junitxml="<tmp>/junit.xml"`, then `<run> python -m coverage xml -o "<tmp>/coverage.xml"`, and leave `--no-cov` out of the stress run below. Without coverage.py, the coverage cannot be measured: report it, with the command that adds it, such as `pipenv install --dev pytest-cov`.
- `stn-tests` prints the tests run, passed, failed and skipped, and the start of each failure. Errors in fixtures and in collection count as failures. `pytest.txt` has the whole output and the warnings: report the deprecations that point at the component's own code.
- With pytest-randomly in the environment, the tests run in random order and the output starts with `Using --randomly-seed=<n>`: rerun with `--randomly-seed=<n>` to reproduce a failure that depends on the order. With pytest-xdist in the configuration (`-n`), keep it: pytest-cov combines the data of the workers.

Then stress the code that runs concurrently. Python has no race detector, so this run is the race check. Run each test that exercises concurrent code 20 times, in development mode (`-X dev`), which also reports coroutines never awaited, unclosed resources and event loop calls from the wrong thread:

```sh
for i in $(seq 20); do <run> python -X dev -m pytest -q --no-cov '<test id>' ... || break; done
```

Pass the ids of those tests, such as `tests/test_store.py::test_concurrent_creates`, never a `-k` expression, and check that each run reports as many tests as ids. With pytest-repeat in the environment, `--count=20` replaces the loop. When the project also tests on the free-threaded build (`python3.14t`), run the stress there too.

## 3. Measure the coverage

From the repository root:

```sh
git diff --name-only --diff-filter=d origin/<base>...HEAD -- ':(glob)<component>/**/*.py' \
  ':(exclude,glob)<component>/**/tests/**' ':(exclude,glob)<component>/**/test_*.py' \
  ':(exclude,glob)<component>/**/*_test.py' ':(exclude,glob)<component>/**/conftest.py' \
  | stn-coverage "<tmp>/coverage.xml" --root <component> --changed - --exclude '<glob>' ...
```

For a component at the root, drop `<component>/` from every pathspec. Each exclusion starts with the component path, like the first pathspec: git matches exclusions after the prefix the pathspecs share, so one without it excludes the wrong files. `stn-coverage` prints the coverage of the whole component and of the changed files. It counts lines, as coverage.py does, and fails when either measure is below 90%. Add `--list` to see the least covered files.

A changed file with no executable code, such as an `__init__.py` with only a docstring, shows as `no code`. A changed file missing from the report is outside the measured `source`, or no test imports it: add its package to `source`, or pass it with `--no-code` when it holds no code.

## 4. Count the new tests

New tests are the test functions the branch adds plus the cases it adds to parametrized tests. Count the functions with `git diff origin/<base>...HEAD -- '*.py' | grep -cE '^\+\s*(async )?def test_'`, and the cases from the same diff.

## Result

- The commands run, and the totals from `stn-tests`.
- The race check: the stress run and its result. Python has no race detector.
- The coverage of the whole component and of the changed files from `stn-coverage`, and the exclusions applied.
- For each failure, the test and the start of its output.
- The tests that need services and did not run, and why.

Remove the temporary directory when the caller has what it needs.
