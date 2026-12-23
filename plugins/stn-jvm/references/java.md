# Java

For the Java code of a component. The stn-jvm skills read the section they need.

## Implement

- Data are records (`record Todo(long id, String title, boolean done) {}`), checked in their compact constructor. A closed set of cases is a sealed interface with records, read with a `switch` over patterns, so that the compiler checks every case is handled.
- Fields are `final` and set in the constructor. Classes that need not be public are package-private, which keeps the API of a package small.
- Lookups that can find nothing return `Optional<T>`. `Optional` is never a field or a parameter, and collections are returned empty, never `null`. Check required arguments with `Objects.requireNonNull`. When the project marks nullness with JSpecify (`@NullMarked`, `@Nullable`), as Spring Framework 7 and JUnit 6 do, new code follows it.
- Exceptions are unchecked and specific: `IllegalArgumentException`, `NoSuchElementException`, or a domain exception (`class TodoNotFoundException extends RuntimeException`). The message says what failed, and the cause is passed on (`new TodoStoreException("...", e)`). Never catch `Throwable` or `Error`, never leave a catch block empty, never call `e.printStackTrace()`.
- Resources are `AutoCloseable` and opened in try-with-resources.
- Logging goes through SLF4J: one `private static final Logger log = LoggerFactory.getLogger(Foo.class)` per class. Values go in placeholders (`log.info("todo {} created", id)`) or in key-value pairs (`log.atInfo().addKeyValue("todo_id", id).log("todo created")`), never concatenated into the message.
- Concurrency:
  - Blocking work on many tasks at once runs on virtual threads: `Executors.newVirtualThreadPerTaskExecutor()`, or the framework's switch. A virtual thread is created per task and never pooled. Limit what the tasks share, such as connections, with a `Semaphore`.
  - Since Java 24, `synchronized` no longer pins a virtual thread to its carrier thread. On older versions, guard blocking code with a `ReentrantLock` instead.
  - Shared state is immutable, held in the `java.util.concurrent` types (`ConcurrentHashMap`, `AtomicLong`, `LongAdder`), or guarded by one lock. Compound actions on a concurrent map use `compute`, `merge` or `putIfAbsent`, never a `get` followed by a `put`.
  - Close executors with try-with-resources, which waits for their tasks. Pass per-request context in a `ScopedValue` (Java 25) rather than a `ThreadLocal`, which leaks between the tasks of a pooled thread.
- HTTP clients: one `java.net.http.HttpClient` per application, built with `connectTimeout(...)`, and a `timeout(...)` on each request. Without them, a call can wait forever.
- SQL goes through `PreparedStatement` parameters or the project's data library, never through input concatenated into SQL, JPQL or HQL.
- Native code: since Java 24, the JVM warns when code loads a native library through JNI without native access, as Netty does: `WARNING: A restricted method in java.lang.System has been called`. A future release will block the call. Grant native access to the code that needs it, with `--enable-native-access=ALL-UNNAMED` on the `java` command, or with `Enable-Native-Access: ALL-UNNAMED` in the manifest of an executable jar.

## Test

- JUnit Jupiter with AssertJ. JUnit 6 needs Java 17. Test classes and methods are package-private and named for the behavior they check (`createRejectsABlankTitle`). `@ParameterizedTest` with `@ValueSource`, `@CsvSource` or `@MethodSource` covers the cases of one behavior, and `@TempDir` gives a test its files.
- Mockito only at the boundaries of the system (`@ExtendWith(MockitoExtension.class)`, `@Mock`). On recent JDKs Mockito attaches its agent at run time and prints `Mockito is currently self-attaching to enable the inline-mock-maker`, which future JDKs will refuse: the fix is to give it to the test JVM as `-javaagent`, as Mockito's documentation describes.
- Concurrency tests: many threads at once from an executor, held at a start gate (`CountDownLatch`), then assert the invariants a race would break. Wait for asynchronous results with Awaitility when the project has it, never with `Thread.sleep`.

## Versions

Use a feature only when the component's Java version has it:

| Java | Features |
|---|---|
| 17 | records; sealed classes and interfaces; pattern matching for `instanceof`; switch expressions; text blocks |
| 21 | virtual threads; record patterns; pattern matching for `switch`; sequenced collections (`getFirst()`, `getLast()`, `reversed()`) |
| 22 | unnamed variables and patterns (`_`); the foreign function and memory API (`java.lang.foreign`) |
| 24 | stream gatherers (`Stream.gather`, `Gatherers`); the class-file API (`java.lang.classfile`); `synchronized` no longer pins virtual threads |
| 25 | scoped values (`ScopedValue`); statements before `super(...)` in constructors; module imports (`import module java.base;`); compact source files and instance `main` methods, with `IO.println`; the key derivation API (`javax.crypto.KDF`) |
| 26 | HTTP/3 in `java.net.http.HttpClient` (`HttpClient.Version.HTTP_3`); the Applet API is removed |

Structured concurrency (`StructuredTaskScope`), lazy constants (`LazyConstant`, which replaced `StableValue`), primitive types in patterns and the PEM API are still previews in Java 27. Use a preview only when the build enables previews (`--enable-preview`).
