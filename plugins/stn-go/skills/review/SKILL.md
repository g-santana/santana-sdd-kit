---
name: review
description: Go adapter for stn:inspect. It gives the Go checks of the code, performance and security reviews, and audits the component's modules for known vulnerabilities. Use when an stn skill asks for the review adapter of a Go component.
argument-hint: <component path> <base> <changed files> <perspective>
user-invocable: false
---

# Go: review

Inputs: $ARGUMENTS. They are the component path (the repository root when empty), the base branch, the changed files and the perspective. Change nothing: report what you find, with `path:line`.

Apply the items of the perspective to the changed code. When the component uses Gin or Fiber, also apply the Review section of `${CLAUDE_PLUGIN_ROOT}/references/gin.md` or `${CLAUDE_PLUGIN_ROOT}/references/fiber.md`. Each item says what goes wrong: that decides whether it is a finding.

## Code

- An error ignored (`_ =`, an unchecked `Close` on a file written to, `rows.Err()` never checked), compared by its string, wrapped without `%w`, or both logged and returned.
- `panic` on an error that can happen, or `log.Fatal` and `os.Exit` outside `main`: they skip the deferred cleanup.
- A goroutine that nobody waits for, or that cannot be stopped: it leaks, and its errors are lost.
- A context stored in a struct, `context.Background()` where a request context exists, or I/O without the context.
- Mutable package-level variables, or an `init` with side effects.
- A `defer` inside a loop, which holds every resource until the function returns.
- Names that stutter (`user.UserService`), packages named `util` or `common`, exported identifiers without a doc comment.
- An interface declared next to its only implementation, with no consumer or test double that needs it.
- Tests that wait for goroutines with `time.Sleep`, helpers without `t.Helper()`, or `t.Parallel()` on shared state.

## Performance

- Allocation on hot paths:
  - a slice or map grown in a loop without capacity (`make([]T, 0, n)`);
  - strings built with `fmt.Sprintf` or `+` in a loop, where `strings.Builder` would do;
  - the same `string` and `[]byte` conversion on every call.
- `regexp.MustCompile` inside a function that runs per request: compile it once, at package level.
- An `http.Client` or a database handle created per request, or a response body not drained and closed, which prevents connection reuse.
- Queries in a loop (N+1), and result sets without a `LIMIT`.
- A `sync.Mutex` held during I/O, or one lock or channel that every request contends for.
- A `go` statement per item or per request without a bound, or a map used as a cache without eviction.
- When the feature has performance criteria, run the benchmarks of the changed packages (`go test -run '^$' -bench . -benchmem ./<package>`) and report ns/op and allocs/op.

## Security

First, audit the modules with `govulncheck ./...`:

- It shows the vulnerabilities the code calls, with their call stacks. Vulnerabilities in modules the code only imports or requires are listed as informational.
- A called vulnerability is a finding in a module the feature adds, upgrades or calls, and a warning in any other module.
- It needs `vuln.go.dev`. When it is offline or not installed, report the audit as not run. The fix is `go install golang.org/x/vuln/cmd/govulncheck@latest`.

When the project configures gosec, alone or in golangci-lint, run it on the changed packages.

Then check the code for:

- SQL built with `fmt.Sprintf` or `+` (injection), and `os/exec` with input in the command or passed to a shell (`sh -c`).
- A file path from input joined and opened without confinement (path traversal): use `os.Root`, or check that the cleaned path stays under its base.
- `text/template` used for HTML instead of `html/template`.
- `math/rand` for tokens, keys or ids instead of `crypto/rand`.
- Secrets compared with `==` or `bytes.Equal` instead of `crypto/subtle.ConstantTimeCompare`.
- `InsecureSkipVerify: true`, or a `tls.Config` whose `MinVersion` is below TLS 1.2.
- An `http.Server` without `ReadHeaderTimeout` (slow clients hold connections), a body read without `http.MaxBytesReader`, or `io.ReadAll` on input with no size limit.
- An outbound request to a URL from input without an allow list (SSRF), or redirects followed to other hosts.
- `net/http/pprof` imported in a program that serves `http.DefaultServeMux`: it registers its handlers there.
- An integer conversion that can overflow, such as `int64` to `int32`, on a value from input.
- State shared between requests, such as a map written by handlers, without a lock: a data race. Run the race tests when in doubt.

## Result

For each item found: `path:line`, the problem, what can go wrong, and the fix. Then the commands run with their results, and the checks not run with the reason.
