# Kotlin

For the Kotlin code of a component. The stn-jvm skills read the section they need.

## Implement

- Data are `data class`es with `val` properties, checked in `init` with `require(...)`. Typed ids and quantities are `@JvmInline value class`es. A closed set of cases is a sealed interface or class, read with a `when` that lists every case and has no `else` branch, so that the compiler checks every case is handled.
- Packages follow the domain. In a project with only Kotlin, the folders may leave out the common root package (`com.example.notes.store` in `src/main/kotlin/store/`): follow what the project does.
- Nullable types only where absence means something, read with `?.`, `?:` and `let`. Never `!!` in production code: it turns a type error into a `NullPointerException`. `lateinit` only for what a framework injects.
- Errors the caller cannot handle are exceptions: `require`, `check`, `error(...)`, or a domain exception. Outcomes the caller must handle are a sealed result type. `runCatching` and `catch (e: Exception)` also catch `CancellationException`: around suspending code, rethrow it.
- Logging goes through SLF4J (`LoggerFactory.getLogger(Foo::class.java)`) or the wrapper the project uses. Values go in placeholders or key-value pairs, or in kotlin-logging's lambdas (`log.info { "note $id created" }`), which build the message only when the level is on.
- Coroutines:
  - Launch in a scope someone owns and cancels: `coroutineScope { }`, the framework's scopes, or a `CoroutineScope` closed with the component. Never `GlobalScope`, and `runBlocking` only in `main` and in tests.
  - Blocking calls (JDBC, files, blocking clients) run in `withContext(Dispatchers.IO)`, CPU work on `Dispatchers.Default`: a suspending function never blocks its thread. Bound waits with `withTimeout`.
  - Cancellation is cooperative: catch `CancellationException` only to clean up and rethrow it.
  - Shared state is guarded by a `Mutex` in suspending code, held in an atomic or concurrent type, or owned by a single coroutine that others reach through a `Channel`. Never suspend inside `synchronized`.
- Compiler options are the project's, such as `allWarningsAsErrors` and `jvmToolchain(25)`. An experimental API or language feature needs the opt-in the project already uses.

## Test

- `kotlin.test`, or JUnit Jupiter with the assertion library the project uses (AssertJ, Kotest assertions, Strikt). MockK for Kotlin types: Kotlin classes are final by default. Test names in backticks (``fun `rejects a blank note`()``) when the project uses them.
- Suspending code runs in `runTest` (`kotlinx-coroutines-test`), whose virtual time skips `delay`: inject the dispatcher (`StandardTestDispatcher`) into the code under test. JUnit 6 also runs `suspend` test functions.
- Concurrency tests: many coroutines at once on a multi-threaded dispatcher (`List(1000) { async(Dispatchers.Default) { ... } }.awaitAll()`), asserting the invariants a race would break.

## Versions

Use a feature only when the component's Kotlin version has it as stable:

| Kotlin | Features |
|---|---|
| 2.0 | the K2 compiler |
| 2.2 | guard conditions in `when` branches (`is Circle if it.radius > 0 ->`); non-local `break` and `continue` in lambdas; multi-dollar string interpolation (`$$"..."`) |
| 2.3 | nested type aliases; `when` exhaustiveness checked through data flow; `kotlin.time.Clock` and `kotlin.time.Instant` |
| 2.4 | context parameters; explicit backing fields; the `kotlin.uuid` API |
| 2.5 | the unused return value checker, on by default; name-based destructuring |

Kotlin 2.1 had the 2.2 features as previews, and 2.2 had context parameters as a preview: a preview needs its compiler flag in the build.
