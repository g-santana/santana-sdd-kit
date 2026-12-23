---
name: implement
description: JVM conventions for stn:plan and stn:implement, covering layout, errors, logging, configuration, concurrency, data access, dependencies and tests in Java and Kotlin components built with Gradle or Maven, with Spring Boot, Quarkus or Ktor when they use them. Use when an stn skill asks for the implement adapter of a Java or Kotlin component.
argument-hint: <component path>
user-invocable: false
---

# JVM: implement

Component: $ARGUMENTS (the repository root when empty).

These are the defaults for Java and Kotlin code. The component's own code and the project rules come first: where the component already does something one way, do it that way, and never add a second library for something it already does.

## 1. Learn the component

1. Find its build with `${CLAUDE_PLUGIN_ROOT}/references/build-tools.md`: the build tool, the project that is the component, and its Java version. Use no feature newer than the versions it targets (the Versions tables of `java.md` and `kotlin.md`).
2. Note its languages and libraries from the build files and the version catalog (`gradle/libs.versions.toml`): the framework, logging, data access, HTTP clients and tests. Read `${CLAUDE_PLUGIN_ROOT}/references/java.md` for its Java code and `kotlin.md` for its Kotlin code. When it uses Spring Boot, Quarkus or Ktor, also read the Implement and Test sections of `spring-boot.md`, `quarkus.md` or `ktor.md` in the same folder: they say what changed in the current major versions.
3. Read the classes next to the change and their tests, to learn the local style: packages, error handling, logging, and how beans and dependencies are wired. Note the checks the build applies, which new code passes:
   - compiler flags, such as `-Werror` and `-Xlint` for Java, or `allWarningsAsErrors` for Kotlin;
   - formatters and linters, such as Spotless, Checkstyle, PMD, SpotBugs, Error Prone, detekt or ktlint.

## 2. Conventions

### Layout and design

- Code lives in `src/main/java` or `src/main/kotlin` and tests in `src/test/...`, in packages by domain (`com.example.todo.auth`). Never name a package `util`, `helpers`, `common` or `misc`.
- Dependencies come through the constructor, so that tests build a class the way production does. No mutable static state.
- What a package does not need to export stays package-private in Java, or `internal` in Kotlin.

### Errors

- Throw specific unchecked exceptions, with a message that says what failed, without secrets, and with the cause passed on.
- Catch the narrowest exception, where it can be handled. Never leave a catch block empty, and never catch `Throwable` or `Error`.
- Translate domain errors to HTTP statuses in one place: the framework's exception mapping.
- Close resources with try-with-resources in Java, or `use` in Kotlin.

### Logging

- Log through SLF4J, with the logger the project uses, configured once by the framework.
- Messages are constant, with the values as placeholders or key-value pairs (`log.atInfo().addKeyValue("todo_id", id).log("todo created")`). Structured formats turn the pairs into fields.
- Never log secrets, tokens, API keys, passwords, personal data or whole bodies.

### Configuration

- Read settings once, at startup, into a typed and validated object, with the framework's binding: `@ConfigurationProperties`, `@ConfigMapping`, or Ktor's configuration. Fail the start with a clear message when a setting is invalid. Secrets have no defaults.
- Business code receives its settings and never calls `System.getenv`.
- The listen address and port are configurable.

### Concurrency

- Request handlers run concurrently and share the beans. The state they share is immutable, held in a concurrent type, or guarded by one lock.
- Blocking work for many tasks runs on virtual threads (Java 21 and newer) or on coroutines in `Dispatchers.IO` (Kotlin). A thread of an event loop (Vert.x, Netty, WebFlux) never blocks.
- Every task has an owner that waits for it or cancels it: a closed executor, or a coroutine scope. Bound waits with timeouts. Never synchronize with sleeps.

### HTTP clients

- One client per application, closed at shutdown, with a connect timeout and a request timeout. Many clients, `java.net.http.HttpClient` among them, wait forever by default.

### Data access

- Use the project's data library (Spring Data, Hibernate, jOOQ, JDBI, Exposed) and its migration tool (Flyway, Liquibase). A schema change comes with its migration.
- Queries take parameters, never values concatenated into SQL, JPQL or HQL.
- Load what the code uses: no N+1 queries, and paginate large results. A transaction covers one unit of work.

### Dependencies

- The JDK and the framework come first. A new dependency needs a reason in the technical spec.
- Declare it the way the build declares the others: through the version catalog, or a BOM that manages its version, at its latest stable release.
- Update the lock and verification files with it (`build-tools.md`).

## 3. Tests

- JUnit Jupiter, with the libraries of `java.md` and `kotlin.md`. Test names say what they expect: one behavior per test, and parameterized tests for the cases of one behavior.
- Test doubles only at the boundaries of the system, with Mockito or MockK, or small fakes. Never mock value types.
- Endpoints are tested through the framework's test support, on the application built the way production builds it (see the framework reference).
- Concurrent code is tested from many threads or coroutines at once, held at a start gate (`CountDownLatch`), asserting the invariants a race would break. Code with timeouts or retries gets a fake clock or a short injected delay, not real sleeps.
- Tests that need external services use Testcontainers, or the framework's dev services. Tag them (`@Tag("integration")`) when the build runs them apart.

## Result

The conventions that apply to the component, in a few lines:
- its build tool, the command that runs its tests (with the settings of the `Sandboxed shells on macOS` section of `build-tools.md` in a sandboxed shell), its Java version and languages;
- the framework and libraries it uses;
- the checks its code must pass;
- where its code departs from the defaults above. Its way wins.
