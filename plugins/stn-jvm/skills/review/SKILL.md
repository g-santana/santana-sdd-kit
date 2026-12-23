---
name: review
description: JVM adapter for stn:inspect. It gives the Java and Kotlin checks of the code, performance and security reviews, and audits the component's dependencies for known vulnerabilities. Use when an stn skill asks for the review adapter of a Java or Kotlin component.
argument-hint: <component path> <base> <changed files> <perspective>
user-invocable: false
---

# JVM: review

Inputs: $ARGUMENTS. They are the component path (the repository root when empty), the base branch, the changed files and the perspective. Change nothing: report what you find, with `path:line`.

Run build commands from the root of the build, as `${CLAUDE_PLUGIN_ROOT}/references/build-tools.md` says: `<gradle>` is its runner, such as `./gradlew`, with the settings that its `Sandboxed shells on macOS` section calls for, and `<project>` the Gradle path of the component's project, such as `:api`, or nothing in a single-project build.

Apply the items of the perspective to the changed code. When the component uses Spring Boot, Quarkus or Ktor, also apply the Review section of `${CLAUDE_PLUGIN_ROOT}/references/spring-boot.md`, `quarkus.md` or `ktor.md` in the same folder. Each item says what goes wrong: that decides whether it is a finding.

## Code

- An exception swallowed: an empty catch block, a handler that only logs where the caller needs to know, `catch (Throwable)` or `catch (Error)`, `e.printStackTrace()`. Or one rethrown as another without its cause.
- A resource opened without try-with-resources or `use`: streams, connections, statements, executors.
- `Optional.get()` or `!!` without a check; `Optional` as a field or a parameter; `null` returned for a collection.
- `equals` without `hashCode`, or either one reading mutable fields, on objects used as map keys or in sets.
- Field injection, mutable static state, or fields that are not final in a bean that requests share.
- In Kotlin:
  - `GlobalScope`, or `runBlocking` outside `main` and tests.
  - `runCatching` or `catch (e: Exception)` around suspending code without rethrowing `CancellationException`.
  - A `lateinit` property read before it is set.
- A preview feature, or an API newer than the component's Java or Kotlin version (the Versions tables of `java.md` and `kotlin.md`).
- Tests that wait with `Thread.sleep`, depend on the order they run in, share mutable static state, or mock value objects.

## Performance

- A blocking call on a thread of an event loop: in WebFlux, in Vert.x, in a Quarkus REST method that returns `Uni`, or in a Ktor handler outside `Dispatchers.IO`. On virtual threads before Java 24, `synchronized` around blocking code.
- A client, connection pool, `JsonMapper` or executor created per request instead of once.
- Queries in a loop (N+1), lazy loading inside a loop, whole tables loaded into memory, or results without pagination.
- A cache without a bound, such as a static map that only grows or Caffeine without `maximumSize`. Likewise a queue or thread pool without one, such as `Executors.newCachedThreadPool()` with blocking tasks.
- Virtual threads with no limit on a resource they share, such as a connection pool, which they exhaust.
- A string built with `+` in a loop, a regex compiled on every call (`String.matches`, `Pattern.compile` inside a method), or boxing in a hot loop.
- When the feature has performance criteria, run the project's benchmarks (JMH), or time the code path in a test, and report the times.

## Security

First, audit the dependencies:

- `osv-scanner scan source -r <component>`, when OSV-Scanner is installed. It reads `gradle.lockfile`, `buildscript-gradle.lockfile`, `gradle/verification-metadata.xml` and `pom.xml`, and resolves the transitive dependencies of a `pom.xml` through the deps.dev API.
- The OWASP Dependency-Check plugin, when the build applies it: `<gradle> <project>:dependencyCheckAnalyze` (`org.owasp.dependencycheck`), or `./mvnw -B org.owasp:dependency-check-maven:check`. Its first run downloads the NVD database, which takes several minutes.
- A vulnerability is a finding in a library the feature adds, upgrades or calls, and a warning in any other.
- The audits need the network (OSV, deps.dev, NVD). When they are offline or not installed, list the resolved versions (`<gradle> <project>:dependencies --configuration runtimeClasspath`), and report the audit as not run, with what would add it, such as installing OSV-Scanner.

When the build applies SpotBugs with Find Security Bugs, or the CI pipeline runs CodeQL or Semgrep, run them on the changed code.

Then check the code for:

- SQL, JPQL, HQL or native queries built with `+`, `concat` or `String.format`: SQL injection. Queries take parameters (`?`, `:name`), and identifiers come from an allow list.
- An expression or template evaluated from input: SpEL (`parseExpression`), OGNL, MVEL, JEXL, or a template engine fed with input.
- `Runtime.exec` or `ProcessBuilder` with input in the command, or behind `sh -c`: command injection. Pass the arguments as a list, without a shell.
- Deserialization of untrusted data: `ObjectInputStream`, XStream, Jackson polymorphic typing (`activateDefaultTyping`, `@JsonTypeInfo(use = Id.CLASS)`), or SnakeYAML without `SafeConstructor`.
- XML from outside parsed with `DocumentBuilderFactory`, `SAXParserFactory`, `XMLInputFactory` or `TransformerFactory` without turning off DTDs and external entities: XXE. Set the `disallow-doctype-decl` feature, or set `XMLConstants.ACCESS_EXTERNAL_DTD` and `ACCESS_EXTERNAL_SCHEMA` to `""`.
- A path from input resolved without confinement: path traversal. Normalize `base.resolve(input)` and check that it `startsWith(base)`.
- An outbound request to a URL from input without an allow list (server-side request forgery), or without timeouts.
- `java.util.Random` or `Math.random` for tokens, keys, ids or passwords, instead of `SecureRandom`.
- Secrets compared with `equals` instead of `MessageDigest.isEqual`: the time of the comparison reveals them.
- Passwords stored with a plain hash instead of a password hasher: Argon2, bcrypt, scrypt, PBKDF2, or Spring Security's `PasswordEncoder`.
- TLS checks turned off: a `TrustManager` that accepts every certificate, or a `HostnameVerifier` that returns `true`.
- Secrets in the code, in default settings or in logs.
- State that requests share in a singleton, changed without synchronization.

## Result

For each item found: `path:line`, the problem, what can go wrong, and the fix. Then the commands run with their results, and the checks not run with the reason.
