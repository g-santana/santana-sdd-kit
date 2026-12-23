---
name: implement
description: Python conventions for stn:plan and stn:implement, covering layout, typing, errors, logging, configuration, async code and concurrency, data access, dependencies and tests in Python 3 components, with FastAPI, Flask, Django or Gunicorn when they use them. Use when an stn skill asks for the implement adapter of a Python component.
argument-hint: <component path>
user-invocable: false
---

# Python: implement

Component: $ARGUMENTS (the repository root when empty).

These are the defaults for Python code. The component's own code and the project rules come first: where the component already does something one way, do it that way, and never add a second library for something it already does.

## 1. Learn the component

1. Find its environment and its Python version with `${CLAUDE_PLUGIN_ROOT}/references/environments.md`. Use no feature newer than the oldest Python version it supports (see Versions below).
2. Note the libraries it uses for the web framework, the server, settings, logging, data access, HTTP clients and tests, from the `Pipfile`, `pyproject.toml` or the requirements files. When it uses FastAPI, Flask, Django or Gunicorn, read the Implement and Test sections of `${CLAUDE_PLUGIN_ROOT}/references/fastapi.md`, `flask.md`, `django.md` or `gunicorn.md` in the same folder.
3. Read the modules next to the change and their tests, to learn the local style: layout, typing, error handling, logging, and how dependencies are wired. Note how the linter and the type checker are configured (`pyproject.toml`, `ruff.toml`, `setup.cfg`, `mypy.ini`, `pyrightconfig.json`): new code passes them.

## 2. Conventions

### Layout and design

- Code lives in a package (`app/`, or `src/<package>/` in the src layout) organized by domain (`app/todos.py`, `app/auth/`), never in modules named `utils`, `helpers`, `common` or `misc`. Tests live in `tests/`.
- Modules and functions are `snake_case`, classes `PascalCase` and constants `UPPER_CASE`. Names private to a module start with `_`.
- Functions take their dependencies as parameters, and classes receive them in `__init__`. No mutable module-level state beyond loggers, constants and the application object the server loads.
- Importing a module only defines things: no network, no file I/O, and no reading of the environment outside the settings code.
- Public modules, classes and functions have docstrings, in the style the code already uses.

### Typing

- Annotate every function signature, with the built-in generics (`list[str]`, `dict[str, int]`), `X | None`, and the abstract types of `collections.abc` (`Iterable`, `Mapping`, `Callable`) for parameters.
- `typing.Protocol` for the interfaces the code depends on. Dataclasses (`@dataclass(frozen=True, slots=True)`), or the project's model library (Pydantic, attrs), for data.
- No `Any` and no `# type: ignore` without a comment that gives the reason.

### Errors

- Raise specific exceptions: the built-ins when they fit (`ValueError`, `LookupError`), or else a small hierarchy per domain (`class TodoNotFound(LookupError)`). Messages say what failed, without secrets.
- Catch the narrowest exception, where it can be handled. No bare `except:`, no `except Exception: pass`. Wrap with `raise TodoError("...") from err` to keep the cause.
- Translate domain errors to HTTP statuses in one place: the framework's exception handlers.
- Release resources with `with` (files, locks, sessions, connections), or `try`/`finally` when there is no context manager.
- `assert` only in tests: `python -O` removes it, so it never checks input.

### Logging

- `logging.getLogger(__name__)` in each module, or the logger the project uses (structlog, loguru). Handlers are configured once, at startup.
- A constant message with the values as fields, `log.info("todo created", extra={"todo_id": todo.id})`, or as `%s` arguments, never formatted into the message with an f-string. Outside development, logs are structured, with the formatter the project uses.
- `log.exception(...)` in an `except` block keeps the traceback.
- Never log secrets, tokens, API keys, passwords, personal data or whole bodies.

### Configuration

- Read the environment once, at startup, into a typed settings object (pydantic-settings, Django settings, or a frozen dataclass), and validate it: fail with a clear message when it is invalid. Secrets have no defaults. Business code receives its settings and never reads `os.environ`.
- The listen address and port are configurable.

### Async code and concurrency

- An `async def` never blocks the event loop: no `time.sleep`, no blocking I/O (`requests`, synchronous database drivers), no long computation. Use async clients (`httpx.AsyncClient`, async drivers), or run the blocking call in a thread with `await asyncio.to_thread(...)`.
- Every task has an owner that waits for it: `asyncio.TaskGroup`, or anyio task groups. Never drop the task that `asyncio.create_task` returns: it can be collected before it finishes, and its exception is lost. Bound waits with `asyncio.timeout(...)`.
- Threads come from an executor that lives as long as the application, never one created per request. State shared between threads is guarded by a `threading.Lock`, and between tasks by an `asyncio.Lock`, or owned by a single task. Never synchronize with sleeps.
- CPU-bound work goes to processes (`ProcessPoolExecutor`) or to the project's task queue, not to request handlers.

### HTTP clients

- Every outbound call has a timeout: `httpx` sets 5 seconds by default, and `requests` none at all. Reuse one client or session per application, closed at shutdown, so connections are pooled.

### Data access

- Use the project's data library (SQLAlchemy, the Django ORM, an async driver) and its migration tool (Alembic, Django migrations). A schema change comes with its migration.
- Queries take parameters (`text("select ... where id = :id")`, `cursor.execute("... where id = %s", (todo_id,))`), never values formatted into the SQL. Sessions and transactions are scoped with `with` blocks.
- Load what the code uses: no N+1 queries (`selectinload` in SQLAlchemy, `select_related` and `prefetch_related` in Django), and paginate large results.

### Dependencies

- The standard library first. A new package needs a reason in the technical spec. Add it with the project's manager (`environments.md`), at its latest stable release, and commit the updated lock with the code that uses it. Never edit a lock by hand.

## 3. Tests

- pytest, unless the project uses `unittest` or Django's runner. Test functions are named for what they expect (`test_create_rejects_an_empty_title`) and use plain `assert`.
- Shared setup goes in fixtures in `conftest.py`, scoped as narrowly as they can be. `@pytest.mark.parametrize` for the cases of one behavior. `tmp_path` for files, `monkeypatch` for the environment and attributes, `caplog` to check the logs.
- Test doubles are small fakes of the protocols the code declares, or `unittest.mock` with `autospec=True` at the boundaries of the system.
- Endpoints are tested through the framework's test client, on the application built the way production builds it (see the framework reference).
- Concurrent code is tested from many threads or tasks at once (`ThreadPoolExecutor`, `asyncio.gather`), asserting the invariants a race would break. Code with timeouts or retries gets a fake clock or a short injected delay, not real sleeps.
- Async tests use the plugin the project has: pytest-asyncio, or the anyio plugin.
- Tests that need external services carry a marker registered in the pytest configuration, such as `@pytest.mark.integration`, and start the services the way the project does (Testcontainers, Compose).
- Code that parses untrusted input gets property-based tests when the project uses Hypothesis.

## Versions

Use a feature only when every Python version the component supports has it:

| Python | Features |
|---|---|
| 3.10 | `match`; `X \| Y` unions; parenthesized context managers; `zip(..., strict=True)`; `@dataclass(slots=True, kw_only=True)` |
| 3.11 | `ExceptionGroup` and `except*`; `asyncio.TaskGroup` and `asyncio.timeout`; `tomllib`; `typing.Self`; `datetime.UTC`; `add_note` on exceptions |
| 3.12 | type parameters (`def first[T](items: list[T]) -> T`, `type Pair = tuple[int, int]`); `typing.override`; `itertools.batched`; nested quotes in f-strings |
| 3.13 | `warnings.deprecated`; `copy.replace`; `typing.TypeIs` and `ReadOnly`; defaults for type parameters; `asyncio.Queue.shutdown`; the experimental free-threaded build |
| 3.14 | annotations evaluated lazily (`annotationlib`); template strings (`t"..."`, `string.templatelib`); `concurrent.interpreters`; `compression.zstd`; `except A, B:` without parentheses; `uuid.uuid7()`; the free-threaded build supported |
| 3.15 | explicit lazy imports (`lazy import json`); the `frozendict` built-in; unpacking in comprehensions (`[*row for row in rows]`); UTF-8 mode by default; the `profiling` package, with a sampling profiler |

## Result

The conventions that apply to the component, in a few lines: its Python version and environment manager, the libraries it uses, the checks its code must pass, and where its code departs from the defaults above. Its way wins.
