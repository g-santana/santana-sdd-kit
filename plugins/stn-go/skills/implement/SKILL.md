---
name: implement
description: Go conventions for stn:plan and stn:implement, covering layout, errors, logging, configuration, context, concurrency, HTTP, data access and tests in Go 1.26+ components, with Gin or Fiber when they use them. Use when an stn skill asks for the implement adapter of a Go component.
argument-hint: <component path>
user-invocable: false
---

# Go: implement

Component: $ARGUMENTS (the repository root when empty).

These are the defaults for Go code. The component's own code and the project rules come first: where the component already does something one way, do it that way, and never add a second library for something it already does.

## 1. Learn the component

1. Read `go.mod`. The `go` line is the language version: use no feature newer than it (see Versions below). Note the module path and the libraries in use for HTTP, data access, logging, configuration and tests.
2. When the component imports Gin (`github.com/gin-gonic/gin`) or Fiber (`github.com/gofiber/fiber/v2` or `/v3`), read the Implement and Test sections of `${CLAUDE_PLUGIN_ROOT}/references/gin.md` or `${CLAUDE_PLUGIN_ROOT}/references/fiber.md`.
3. Read the packages next to the change and their tests, to learn the local style: layout, naming, error handling, logging, and how dependencies are wired.

## 2. Conventions

### Layout and design

- `cmd/<app>/main.go` only wires the application: configuration, logger, dependencies, server and shutdown. The code lives in packages under `internal/`, organized by domain (`internal/todo`, `internal/auth`), never in packages named `util`, `common`, `helpers` or `models`.
- Package names are short, lower case and singular, and the names they export do not repeat them: `auth.Middleware`, not `auth.AuthMiddleware`.
- Interfaces are small and declared by the package that uses them. Constructors (`NewService(...)`) take their dependencies and return concrete types.
- No mutable package-level state: dependencies are fields set by constructors. `init` does nothing beyond the registration a library requires.
- Exported names have doc comments that start with the name.

### Errors

- Return errors, adding context once per layer: `fmt.Errorf("load todo %d: %w", id, err)`. Messages are lower case, with no final punctuation and no "failed to".
- Check sentinel errors (`var ErrNotFound = errors.New("todo not found")`) with `errors.Is`, and error types with `errors.As`, or `errors.AsType[*NotFoundError](err)` from Go 1.26. Never compare error strings.
- Handle each error once: log it or return it, never both. Translate domain errors to HTTP statuses in one place.
- No `panic` for errors that can happen: `Must` helpers only at startup, on constant input. Check every error, including `Close` on files written to and `rows.Err()`.

### Logging

- `log/slog`, unless the project uses another logger, with a JSON handler outside development. Log a constant message with attributes: `logger.Info("todo created", "todo_id", id)`. Keys are snake_case and the same across the code.
- The logger is passed in, not read from a global. Request-scoped attributes, such as the request id, are added by middleware.
- Never log secrets, tokens, API keys, passwords, personal data or whole bodies.

### Configuration

- Read the environment once, in `main`, into a typed struct, and validate it: exit with a clear message when it is invalid. Secrets have no defaults. Business code never reads the environment.
- The listen address is configurable (`ADDR` or `PORT`, as the project does).

### Context and timeouts

- Functions that do I/O or can block take `ctx context.Context` as their first parameter and pass it on. Never store a context in a struct.
- Every outbound call has a deadline: `http.Client{Timeout: ...}`, or a context with a timeout.

### HTTP with net/http

- Routes use the method and wildcard patterns of `http.ServeMux`: `mux.HandleFunc("GET /todos/{id}", h.get)` and `r.PathValue("id")`.
- The `http.Server` sets `ReadHeaderTimeout`, `ReadTimeout`, `WriteTimeout` and `IdleTimeout`, and shuts down gracefully: `signal.NotifyContext` for `SIGINT` and `SIGTERM`, then `srv.Shutdown` with a timeout.
- Bodies are capped with `http.MaxBytesReader` before they are decoded. Responses set `Content-Type`, and errors share one JSON format.
- Handlers stay thin: decode and validate the input, call the service, encode the output.

### Concurrency

- Every goroutine has an owner that waits for it (`sync.WaitGroup.Go` from Go 1.25, or `errgroup`) and a way to stop (its context). No goroutine is started per item or per request without a bound: use a worker pool or a semaphore.
- Shared state is guarded by a `sync.Mutex`, or owned by one goroutine. Counters use the `sync/atomic` types. Never synchronize with `time.Sleep`. Only the sender closes a channel.

### Data access

- Use the project's database library (`database/sql`, pgx, sqlc, GORM) and its migration tool.
- Queries take parameters (`$1`, `?`), never values formatted into the SQL. Use the `Context` variants, `defer rows.Close()` and check `rows.Err()`. After `BeginTx`, `defer tx.Rollback()`.

### Dependencies

- The standard library first. A new module needs a reason in the technical spec. Add it with `go get <module>@<version>`, at its latest stable release, then run `go mod tidy`. Never edit `go.sum` by hand.

## 3. Tests

- Table-driven tests with `t.Run(tc.name, ...)`, named for what they expect. `t.Parallel()` for tests that share nothing (never with `t.Setenv`). `t.Helper()` in helpers, `t.Cleanup`, `t.TempDir()` and `t.Context()`.
- Assert with the standard library (`if got != want { t.Errorf("Parse(%q) = %v, want %v", in, got, want) }`), or with the library the project uses, such as testify or go-cmp.
- Test doubles are small hand-written fakes of the interfaces the package declares, or come from the project's mock generator.
- HTTP handlers are tested with `httptest.NewRequest` and `httptest.NewRecorder`. End-to-end tests start the real router behind `httptest.NewServer` and call it with an `http.Client`.
- Concurrent code is tested from many goroutines at once, under `-race`. Code with timers, timeouts or tickers is tested with `testing/synctest` instead of sleeps.
- Tests that need external services carry a build tag, such as `//go:build integration`, and start the services the way the project does (Testcontainers, Compose).
- Code that parses untrusted input gets a fuzz test (`func FuzzParse(f *testing.F)`). Benchmarks loop with `for b.Loop()`.
- Test data and golden files go in `testdata/`.

## Versions

Use a feature only when the `go` line of `go.mod` is at least its version:

| Go | Features |
|---|---|
| 1.22 | a new variable per loop iteration; `for i := range n`; method and wildcard patterns in `http.ServeMux` |
| 1.23 | iterators: `range` over functions, the `iter` package, `slices.Collect`, `maps.Keys` |
| 1.24 | generic type aliases; `omitzero` in JSON tags; `t.Context()` and `b.Loop()`; `os.Root` for file access confined to a directory; `tool` directives in `go.mod` |
| 1.25 | `sync.WaitGroup.Go`; `testing/synctest`; `http.CrossOriginProtection` |
| 1.26 | `errors.AsType`; `new` with an expression, such as `new(42)` |
| 1.27 | generic methods; `encoding/json/v2` and `encoding/json/jsontext`; the `uuid` package; the `goroutineleak` profile; `synctest.Sleep` |

## Result

The conventions that apply to the component, in a few lines: its Go version, the libraries it uses, and where its code departs from the defaults above. Its way wins.
