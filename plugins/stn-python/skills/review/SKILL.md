---
name: review
description: Python adapter for stn:inspect. It gives the Python checks of the code, performance and security reviews, and audits the component's dependencies for known vulnerabilities. Use when an stn skill asks for the review adapter of a Python component.
argument-hint: <component path> <base> <changed files> <perspective>
user-invocable: false
---

# Python: review

Inputs: $ARGUMENTS. They are the component path (the repository root when empty), the base branch, the changed files and the perspective. Change nothing: report what you find, with `path:line`.

Apply the items of the perspective to the changed code. When the component uses FastAPI, Flask, Django or Gunicorn, also apply the Review section of `${CLAUDE_PLUGIN_ROOT}/references/fastapi.md`, `flask.md`, `django.md` or `gunicorn.md` in the same folder. Each item says what goes wrong: that decides whether it is a finding.

## Code

- An exception swallowed (a bare `except:`, `except Exception: pass`, or a handler that only logs where the caller needs to know), or one re-raised as another without `from err`.
- A mutable default argument (`def add(item, items=[])`) that the function changes: every call shares it.
- `assert` that checks input or state in production code: `python -O` removes it.
- Mutable module-level state changed at run time, or an import with side effects (I/O, network, reading the environment outside the settings code).
- A file, lock, session or connection opened without `with` or a `finally` that closes it.
- Naive datetimes (`datetime.now()` without a time zone, `datetime.utcnow()`) compared with or stored next to aware ones.
- A task from `asyncio.create_task` that nobody keeps or awaits: it can be collected before it finishes, and its exception is lost.
- A closure created in a loop that reads the loop variable later (`lambda: i`): every closure sees the last value.
- Public functions without type annotations where the project type-checks, or `Any` and `# type: ignore` without a reason.
- `print` instead of logging, or log messages built with f-strings.
- Tests that wait with `time.sleep`, depend on the order they run in, or mock without `autospec`, so that a changed signature still passes.

## Performance

- Blocking calls inside `async def`: `requests`, `time.sleep`, synchronous drivers, large file reads. They stall every request on the event loop.
- An HTTP client, session, connection pool, thread pool or process pool created per request instead of once.
- Queries in a loop (N+1), whole tables loaded into memory, or results without pagination.
- Membership tests on a list in a loop where a `set` or a `dict` would do, or a large string built with `+=` in a loop instead of `"".join(...)`.
- A cache without a bound (`functools.cache`, `lru_cache(maxsize=None)`, a module-level dict), or `lru_cache` on a method, which keeps every `self` alive.
- CPU-bound work in a request handler, which holds the worker and the GIL.
- When the feature has performance criteria, run the project's benchmarks (pytest-benchmark), or time the code path with `<run> python -m timeit`, and report the times.

## Security

First, audit the dependencies:

- With pipenv, `pipenv audit --locked` audits the lock. Run it only when pip-audit is in the environment (`<run> python -m pip_audit --version`): otherwise pipenv offers to install it, and yes is the default answer. With other managers, `<run> python -m pip_audit` audits the environment, and `pip-audit -r <requirements file>` a requirements file.
- `osv-scanner scan source --lockfile=<lock file>`, when OSV-Scanner is installed, reads `Pipfile.lock`, `poetry.lock`, `uv.lock`, `pylock.toml` and pinned requirements files.
- A vulnerability is a finding in a package the feature adds, upgrades or calls, and a warning in any other package.
- The audits need the network (PyPI, OSV). When they are offline or not installed, report the audit as not run, with the command that adds it, such as `pipenv install --dev pip-audit`.

When the project configures bandit, or ruff's `S` rules (flake8-bandit), run them on the changed files.

Then check the code for:

- SQL built with f-strings, `%`, `.format()` or `+`: SQL injection. Queries take parameters.
- `subprocess` with `shell=True`, `os.system` or `os.popen` with input in the command: command injection. Pass a list of arguments without a shell.
- `pickle`, `marshal`, `shelve`, `yaml.load` without `SafeLoader`, or `eval` and `exec` on data from outside: they run code.
- A path from input joined and opened without confinement: path traversal, since `os.path.join` drops the base when the name is absolute, and `..` climbs out. Resolve it and check `path.resolve().is_relative_to(base.resolve())`.
- HTML templates with autoescape off, or `Markup`, `|safe` and `mark_safe` on input: cross-site scripting.
- `random` for tokens, keys, ids or passwords, instead of `secrets`.
- Secrets compared with `==` instead of `hmac.compare_digest`: the time of the comparison reveals them.
- Passwords stored with a plain hash (`hashlib.sha256`, `md5`) instead of a password hasher (argon2, bcrypt, scrypt, or the framework's hashers).
- TLS verification off: `verify=False`, `ssl.CERT_NONE`, `ssl._create_unverified_context()`.
- An outbound request to a URL from input without an allow list (server-side request forgery), or without a timeout.
- XML from outside parsed by a parser that resolves external entities: use `defusedxml`.
- Secrets in the code, in setting defaults or in logs.
- State shared between requests, such as a dict that `def` routes or threaded workers change, without a lock: the GIL does not make a read-modify-write atomic.

## Result

For each item found: `path:line`, the problem, what can go wrong, and the fix. Then the commands run with their results, and the checks not run with the reason.
