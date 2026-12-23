---
name: build
description: Python adapter for stn:build. It checks the lock and the dependencies, compiles, lints and type-checks a Python component with the checks the project configures, then starts the component locally and smoke-tests its endpoints. Use when an stn skill asks for the build adapter of a Python component.
argument-hint: <component path> <layer> <endpoints>
user-invocable: false
---

# Python: build

Inputs: $ARGUMENTS. They are the component path (the repository root when empty), the layer, and the endpoints to smoke-test with the status and response each one should give.

Run the commands from the component directory, through its environment as `${CLAUDE_PLUGIN_ROOT}/references/environments.md` says: `<run>` below is its runner, such as `pipenv run`. Keep logs and caches in a temporary directory outside the repository: `mktemp -d "${TMPDIR:-/tmp}/stn.XXXXXX"`, since a bare `mktemp -d` ignores `TMPDIR` on macOS. Shell variables do not survive between commands: note the directory and the port, and use them literally.

## 1. Checks

| Check | Command | Passes when |
|---|---|---|
| Lock | the lock check of `environments.md`, such as `pipenv verify` | the lock matches the manifest |
| Dependencies | `<run> python -m pip check` (`uv pip check` with uv) | no requirement is broken |
| Compile | `PYTHONPYCACHEPREFIX=<tmp>/pycache <run> python -m compileall -q <packages>` | it exits 0 |
| Lint | `<run> ruff check .` | it reports nothing |
| Format | `<run> ruff format --check .` | it lists no file |
| Types | `<run> mypy` | it reports no error |
| Framework | the Build section of `fastapi.md`, `flask.md`, `django.md` or `gunicorn.md`, in `${CLAUDE_PLUGIN_ROOT}/references/` | its checks pass |

- **Lint** is configured when `pyproject.toml` has `[tool.ruff]`, a `ruff.toml` or `.ruff.toml` exists, or the pre-commit hooks or the CI pipeline run ruff. flake8 (`.flake8`, `[flake8]` in `setup.cfg` or `tox.ini`) and pylint (`.pylintrc`, `[tool.pylint]`) count the same way. A configured linter must run, with its configuration. Without one, run `ruff check` with its default rules when ruff is installed.
- **Format** runs only when a formatter is configured: `[tool.ruff.format]`, `[tool.black]`, or a pre-commit hook or CI step that runs one. Run that formatter in check mode, such as `black --check .`.
- **Types** run only when a type checker is configured: mypy (`[tool.mypy]`, `mypy.ini`, `.mypy.ini`, `[mypy]` in `setup.cfg`), pyright (`[tool.pyright]`, `pyrightconfig.json`) or ty (`[tool.ty]`, `ty.toml`). It runs with the project's configuration.
- Take the tools from the environment, where the project declares them, or else from the machine. A tool that does not support the component's Python version cannot run. When a configured check cannot run, stop and say how to fix it, such as `pipenv install --dev ruff` or an upgrade of the dev dependency. Never install a tool or change its configuration without the user's approval.
- Fix the code, not the checks. A `# noqa`, a `# type: ignore` or a rule turned off needs the user's approval and a comment with the reason.

## 2. Start the application

1. Find how production starts it: the `Procfile`, the `CMD` or `ENTRYPOINT` of the `Dockerfile`, `gunicorn.conf.py`, the scripts of the `Pipfile` or `pyproject.toml`, or the README. Run that command with the address replaced, or else the start command of the framework reference.
2. Find its configuration in the code that reads the environment, `PATTERNS.md`, the README or `.env.example`:
   - Listen on `127.0.0.1` and a free port: `python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])'`.
   - Point the services it needs to local emulators, and the database to a throwaway one.
   - Generate its secrets with `openssl rand -hex 32`.
   - When the address is not configurable, use the one it has and say so in the result.
3. Start it in the background with its output in the temporary directory, in the same shell command as the smoke tests and the stop below: `<run> gunicorn <module>:<app> --bind 127.0.0.1:<port> > <tmp>/app.log 2>&1 & pid=$!; trap 'kill $pid 2>/dev/null' EXIT`. `pipenv run` replaces itself with the command, so the id is the server's. The trap stops it even when a step fails, and a sandboxed shell may not be allowed to signal a process that an earlier command started. Never use `pkill` or `killall`.
4. Wait up to 30 seconds until it is ready, by its health endpoint or its port: `for i in $(seq 60); do curl -fsS http://127.0.0.1:<port>/health > /dev/null && break; sleep 0.5; done`. When it does not start, read `app.log`.

A start that must fail, such as one with an invalid configuration, runs in the foreground: it must exit non-zero with a clear message and leave nothing listening on the port.

## 3. Smoke test

For each endpoint, run `curl -sS -o <tmp>/body -w '%{http_code}\n' -X <method> -H '<header>' http://127.0.0.1:<port><path>`. Compare the status, the headers that matter and the body with what the specs say. Cover the error cases the specs define as well as the success.

Then read `app.log`. It must contain none of the secrets you generated (`grep -F '<value>'`), and the application's lines must be structured.

## 4. Stop

End the command by stopping the process by its id (`kill $pid; wait $pid`: Gunicorn and Uvicorn shut down gracefully on `SIGTERM`) and checking that the port is free again. Then remove the temporary directory. Stop only the processes you started.

## Result

- Each check with its command and result: passed, failed with its output, or not run and why.
- The address the application listened on.
- Each endpoint with its expected and actual status.
