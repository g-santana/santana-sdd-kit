---
name: build
description: TypeScript adapter for stn:build. It type-checks, lints, formats and builds a TypeScript or JavaScript component with the tools its package.json declares, then starts it locally and smoke-tests its endpoints or pages. Use when an stn skill asks for the build adapter of a TypeScript or JavaScript component.
argument-hint: <component path> <layer> <endpoints>
user-invocable: false
---

# TypeScript: build

Inputs: $ARGUMENTS. They are the component path (the repository root when empty), the layer, and the endpoints or pages to smoke-test, with the status and response each one should give.

Run every command from the component's directory, through its package manager, as `${CLAUDE_PLUGIN_ROOT}/references/package-managers.md` says. Below, `<run>` runs a script, such as `npm run`, and `<exec>` runs a tool, such as `npx --no --`.

Keep logs in a temporary directory outside the repository: `mktemp -d "${TMPDIR:-/tmp}/stn.XXXXXX"`, since a bare `mktemp -d` ignores `TMPDIR` on macOS. Shell variables do not survive between commands: note the directory and the port, and use them literally.

## 1. Checks

Run each check the project declares, through its script when it has one, with the output in the temporary directory:

| Check | Command | Passes when |
|---|---|---|
| Types | the `typecheck` script, or `<exec> tsc --noEmit -p <tsconfig>` for each `tsconfig` the build uses; `vue-tsc --noEmit` for Vue; the `check` script (`svelte-check`) for Svelte | no error |
| Lint | the `lint` script: ESLint, Oxlint or Biome | no error, and no warning in a changed file |
| Format | the format check: `prettier --check .`, `biome format`, or the `format:check` script | it lists no file |
| Tests | the test gate, which ran them | they passed |
| Build | the `build` script, such as `tsc -p tsconfig.build.json`, `nest build` or `vite build` | it exits 0 |
| Framework | the Build section of `express.md`, `nestjs.md`, `react.md`, `vue.md` or `svelte.md`, in `${CLAUDE_PLUGIN_ROOT}/references/` | its checks pass |

- Run the checks as the project configures them, and only the ones it declares. A project that declares no check of a kind reports it as "none configured". Never add a tool the project does not declare.
- Run the checking form of each tool, never the one that writes: `prettier --check`, not `--write`; `eslint`, not `eslint --fix`.
- These tools exit 1 when they find problems, and 2 when they cannot run, as ESLint does with a broken configuration, or Prettier with a missing file. Report an exit of 2 as the tool failing, with its message.
- When a check fails because of the tool, stop and say how to fix it. Examples are typescript-eslint on TypeScript 7 (`typescript.md`), a Node.js version the project does not support, or an install script that did not run (`package-managers.md`). Never change the configuration to get around it.
- Fix the code, not the checks. Running the formatter on the changed files (`<exec> prettier --write <files>`) fixes the code. An `eslint-disable` comment, a `@ts-ignore`, a `@ts-expect-error`, an `any` or a rule turned off needs the user's approval and a comment with the reason.

## 2. Start the application

1. Find how production starts it: the `CMD` or `ENTRYPOINT` of the `Dockerfile`, a `Procfile`, the deployment manifests, the `start` script, or the README. Build it the same way with the `build` script, then start the output with `node`:

   | Component | Start |
   |---|---|
   | a service compiled with `tsc` or `nest build` | `node dist/<entry>.js`, such as `node dist/server.js` or `node dist/main.js` |
   | a service that runs its `.ts` files (`node.md`) | `node src/<entry>.ts` |
   | SvelteKit with `@sveltejs/adapter-node` | `node build` |
   | a front end built with Vite | `node_modules/.bin/vite preview --host 127.0.0.1 --port <port> --strictPort` |

   Start the process itself. Never use `npm start`, `npx`, `nest start`, a dev server or a watcher (`tsx watch`, `node --watch`): they run the application as a child of their own process, out of reach of a stop by its id.
2. Find its configuration in the code that reads it, `PATTERNS.md`, the README or `.env.example`:
   - Listen on `127.0.0.1` and a free port: `python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])'`. Most services read `HOST` and `PORT`.
   - Point the services it needs to local emulators, and the database to a throwaway one.
   - Generate its secrets with `openssl rand -hex 32`.
   - Pass the settings as variables of the command, never in a `.env` file of the repository.
   - When the address is not configurable, use the one it has and say so in the result.
3. Start it in the background, with its output in the temporary directory, in the same shell command as the smoke tests and the stop below:

   ```sh
   HOST=127.0.0.1 PORT=<port> <settings> node dist/server.js > <tmp>/app.log 2>&1 & pid=$!
   trap 'kill $pid 2>/dev/null' EXIT
   ```

   The trap stops it even when a step fails, and a sandboxed shell may not be allowed to signal a process that an earlier command started. Never use `pkill` or `killall`.
4. Wait up to 30 seconds until it is ready, by its health endpoint or its port: `for i in $(seq 60); do curl -fsS http://127.0.0.1:<port><health path> > /dev/null && break; sleep 0.5; done`. When it does not start, read `app.log`.

A start that must fail, such as one with an invalid configuration, must exit non-zero with a clear message, and leave nothing listening on the port. macOS has no `timeout` command, so bound it with a wait of its own:

```sh
node dist/server.js > <tmp>/bad.log 2>&1 & pid=$!
for i in $(seq 60); do kill -0 $pid 2>/dev/null || break; sleep 0.5; done
kill $pid 2>/dev/null; wait $pid; echo "exit=$?"
```

An exit of 143 means it was still running after 30 seconds: the start did not fail.

## 3. Smoke test

For each endpoint, run `curl -sS -o <tmp>/body -w '%{http_code} %{content_type}\n' -X <method> -H '<header>' http://127.0.0.1:<port><path>`. Compare the status, the headers that matter and the body with what the specs say. Cover the error cases the specs define as well as the success. For a front end, ask for the page, then for each script and stylesheet it links.

Then read `app.log`. It must contain none of the secrets you generated (`grep -F '<value>'`). The application's lines must be structured when the project configures structured logs.

## 4. Stop

End the command by stopping the process by its id: `kill $pid; wait $pid`. A process that handles `SIGTERM` closes its server and exits as its handler decides, usually with 0. One that does not handle it ends at once with 143. Both are the normal end of a stop. Check that the port is free again, then remove the temporary directory. Stop only the processes you started.

## Result

- Each check with its command and result: passed, failed with its output, or not run and why.
- The address the application listened on.
- Each endpoint with its expected and actual status.
