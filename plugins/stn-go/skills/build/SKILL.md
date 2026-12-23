---
name: build
description: Go adapter for stn:build. It builds, vets, formats and lints a Go component with the checks the project configures, then starts the component locally and smoke-tests its endpoints. Use when an stn skill asks for the build adapter of a Go component.
argument-hint: <component path> <layer> <endpoints>
user-invocable: false
---

# Go: build

Inputs: $ARGUMENTS. They are the component path (the repository root when empty), the layer, and the endpoints to smoke-test with the status and response each one should give.

Run the commands from the component directory. Keep binaries and logs in a temporary directory outside the repository: `mktemp -d "${TMPDIR:-/tmp}/stn.XXXXXX"`, since a bare `mktemp -d` ignores `TMPDIR` on macOS. Shell variables do not survive between commands: note the directory and the port, and use them literally.

## 1. Checks

| Check | Command | Passes when |
|---|---|---|
| Build | `go build ./...` | it exits 0 |
| Vet | `go vet ./...` | it reports nothing |
| Format | `gofmt -l .` | it lists no file |
| Modules | `go mod tidy -diff` | it prints no diff |
| Lint | `golangci-lint run ./...` | it reports no issue |
| Static analysis | `staticcheck ./...` | it reports nothing |

- **Lint** is configured when `.golangci.yml`, `.golangci.yaml`, `.golangci.toml` or `.golangci.json` exists in the component or a directory above it. A configured linter must run, and its configuration decides the linters and formatters. When it enables formatters, also run `golangci-lint fmt --diff`. Without a configuration, run golangci-lint with its standard linters if it is installed.
- **Static analysis** is configured when a `staticcheck.conf` exists or the CI pipeline runs staticcheck. Otherwise, run it if it is installed.
- A configuration with `version: "2"` needs golangci-lint v2 (`golangci-lint version`). A linter built with a Go older than the `go` line refuses to load the packages: it is a tool that cannot run. When a configured check cannot run, stop and say how to fix the tool, such as installing a release built with a current Go. Never change the configuration to get around it.
- Take tools from the project when it declares them (`tool` directives in `go.mod`, run with `go tool <name>`), or else from the machine. Never install one without the user's approval. For a tool that is missing or too old, give the command that fixes it: `go install github.com/golangci/golangci-lint/v2/cmd/golangci-lint@latest` or `go install honnef.co/go/tools/cmd/staticcheck@latest` on the machine, or `go get -tool <package>` to declare it in the project.
- Fix the code, not the checks. A `//nolint` or a disabled linter needs the user's approval and a comment with the reason.

## 2. Start the application

1. Find the main packages with `go list -f '{{if eq .Name "main"}}{{.ImportPath}}{{end}}' ./...`, and take the one that serves the endpoints.
2. Build it into the temporary directory: `go build -o <tmp>/app ./cmd/<app>`.
3. Find its configuration in the code that reads the environment, `PATTERNS.md`, the README or `.env.example`:
   - Listen on `127.0.0.1` and a free port: `python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])'`.
   - Point the services it needs to local emulators.
   - Generate its secrets with `openssl rand -hex 32`.
   - When the address is not configurable, use the one it has and say so in the result.
4. Start it in the background with its output in the temporary directory, in the same shell command as the smoke tests and the stop below: `<tmp>/app > <tmp>/app.log 2>&1 & pid=$!; trap 'kill $pid 2>/dev/null' EXIT`. The trap stops it even when a step fails, and a sandboxed shell may not be allowed to signal a process that an earlier command started. Never use `pkill` or `killall`.
5. Wait up to 30 seconds until it is ready, by its health endpoint or its port: `for i in $(seq 60); do curl -fsS http://127.0.0.1:<port>/health > /dev/null && break; sleep 0.5; done`. When it does not start, read `app.log`.

## 3. Smoke test

For each endpoint, run `curl -sS -o <tmp>/body -w '%{http_code}\n' -X <method> -H '<header>' http://127.0.0.1:<port><path>`. Compare the status, the headers that matter and the body with what the specs say. Cover the error cases the specs define as well as the success.

Then read `app.log`. It must contain none of the secrets you generated (`grep -F '<value>'`), and its lines must be structured.

## 4. Stop

End the command by stopping the process by its id (`kill $pid; wait $pid`) and checking that the port is free again. Then remove the temporary directory. Stop only the processes you started.

## Result

- Each check with its command and result: passed, failed with its output, or not run and why.
- The address the application listened on.
- Each endpoint with its expected and actual status.
