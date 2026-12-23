---
name: build
description: JVM adapter for stn:build. It compiles, packages and checks a Java or Kotlin component with the checks its Gradle or Maven build applies, then starts the component locally and smoke-tests its endpoints. Use when an stn skill asks for the build adapter of a Java or Kotlin component.
argument-hint: <component path> <layer> <endpoints>
user-invocable: false
---

# JVM: build

Inputs: $ARGUMENTS. They are the component path (the repository root when empty), the layer, and the endpoints to smoke-test with the status and response each one should give.

Run the build from its root, as `${CLAUDE_PLUGIN_ROOT}/references/build-tools.md` says. Below:
- `<gradle>` is its runner, such as `./gradlew`, with the settings that the `Sandboxed shells on macOS` section of `build-tools.md` calls for;
- `<project>` is the Gradle path of the component's project, such as `:api`, or nothing in a single-project build;
- `<dir>` is that project's directory, relative to the root of the build.

Keep logs in a temporary directory outside the repository: `mktemp -d "${TMPDIR:-/tmp}/stn.XXXXXX"`, since a bare `mktemp -d` ignores `TMPDIR` on macOS. Shell variables do not survive between commands: note the directory and the port, and use them literally.

## 1. Checks

```sh
<gradle> <project>:build --continue --console=plain > "<tmp>/build.txt" 2>&1
```

`build` compiles, packages, and runs `check`, which holds the tests and every verification task the build applies. Tests that are up to date since the test gate do not run again. With Maven, run `./mvnw -B verify`. Report each check from the output:

| Check | Where it shows | Passes when |
|---|---|---|
| Compile | `compileJava`, `compileKotlin`, `compileTestJava`, `compileTestKotlin` | no error, and no warning in a changed file |
| Format | `spotlessCheck`, `ktlintCheck`, or the Maven plugin bound to `verify` | it lists no file |
| Lint and static analysis | `checkstyleMain`, `pmdMain`, `spotbugsMain`, `detekt`, Error Prone inside the compile task | it reports nothing |
| Tests | `test`, and the test tasks `check` holds | they pass |
| Package | `bootJar`, `quarkusBuild`, `shadowJar` or `jar`, and `assemble` | it exits 0 |
| Framework | the Build section of `spring-boot.md`, `quarkus.md` or `ktor.md`, in `${CLAUDE_PLUGIN_ROOT}/references/` | its checks pass |

- The checks run as the build configures them, and only the ones it applies. A build that applies none of a kind reports it as "none configured": never apply a plugin the build does not declare.
- Compiler warnings in the changed files are warnings in the result, and errors when the build makes them errors (`-Werror`, `allWarningsAsErrors`).
- When a check fails because of the tool, such as a JDK the build does not support, stop and say how to fix it. Never change the build to get around it.
- Fix the code, not the checks. Running the formatter on the changed files (`<gradle> <project>:spotlessApply`) fixes the code. A `@SuppressWarnings`, a `@Suppress`, a `spotless:off` comment or a rule turned off needs the user's approval and a comment with the reason.

## 2. Start the application

1. Find how production starts it: the `ENTRYPOINT` or `CMD` of the `Dockerfile`, a `Procfile`, the deployment manifests, or the README. Then package it the same way:

   | Framework | Package | Start |
   |---|---|---|
   | Spring Boot | `<gradle> <project>:bootJar` | `java -jar <dir>/build/libs/<name>-<version>.jar` |
   | Quarkus | `<gradle> <project>:quarkusBuild` | `java -jar <dir>/build/quarkus-app/quarkus-run.jar` |
   | Ktor | `<gradle> <project>:buildFatJar` | `java -jar <dir>/build/libs/<name>-all.jar` |
   | the `application` plugin | `<gradle> <project>:installDist` | `<dir>/build/install/<name>/bin/<name>`, a script that ends in `exec java` |

   Never start it through the build tool, with `bootRun`, `quarkusDev`, `run` or `spring-boot:run`: the application then runs under Gradle or Maven, out of reach of a stop by its id.
2. Find its configuration in the code that reads it, `application.properties` or `application.yaml`, `PATTERNS.md`, the README or `.env.example`:
   - Listen on `127.0.0.1` and a free port, with the options of the framework reference: `python3 -c 'import socket; s=socket.socket(); s.bind(("127.0.0.1", 0)); print(s.getsockname()[1])'`.
   - Point the services it needs to local emulators, and the database to a throwaway one.
   - Generate its secrets with `openssl rand -hex 32`.
   - When the address is not configurable, use the one it has and say so in the result.
3. Start it in the background with its output in the temporary directory, and with `-Djava.io.tmpdir` in a sandboxed shell (`build-tools.md`), in the same shell command as the smoke tests and the stop below: `java -jar <jar> <options> > <tmp>/app.log 2>&1 & pid=$!; trap 'kill $pid 2>/dev/null' EXIT`. The trap stops it even when a step fails, and a sandboxed shell may not be allowed to signal a process that an earlier command started. Never use `pkill` or `killall`.
4. Wait up to 60 seconds until it is ready, by its health endpoint or its port: `for i in $(seq 120); do curl -fsS http://127.0.0.1:<port><health path> > /dev/null && break; sleep 0.5; done`. When it does not start, read `app.log`.

A start that must fail, such as one with an invalid configuration, must exit non-zero with a clear message and leave nothing listening on the port. macOS has no `timeout` command, so bound it with a wait of its own:

```sh
java -jar <jar> <options> > <tmp>/bad.log 2>&1 & pid=$!
for i in $(seq 120); do kill -0 $pid 2>/dev/null || break; sleep 0.5; done
kill $pid 2>/dev/null; wait $pid; echo "exit=$?"
```

An exit of 143 means it was still running after 60 seconds: the start did not fail.

## 3. Smoke test

For each endpoint, run `curl -sS -o <tmp>/body -w '%{http_code} %{content_type}\n' -X <method> -H '<header>' http://127.0.0.1:<port><path>`. Compare the status, the headers that matter and the body with what the specs say. Cover the error cases the specs define as well as the success.

Then read `app.log`. It must contain none of the secrets you generated (`grep -F '<value>'`), and the application's lines must be structured when the project configures structured logs.

## 4. Stop

End the command by stopping the process by its id: `kill $pid; wait $pid`. The JVM runs its shutdown hooks on `SIGTERM` and exits with 143, the normal end of a stop. Check that the port is free again, then remove the temporary directory. Stop only the processes you started: the Gradle daemon is not one of them.

## Result

- Each check with its command and result: passed, failed with its output, or not run and why.
- The address the application listened on.
- Each endpoint with its expected and actual status.
