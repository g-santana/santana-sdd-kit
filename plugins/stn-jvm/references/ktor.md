# Ktor

For components built on Ktor: `io.ktor` dependencies, usually with the `io.ktor.plugin` Gradle plugin. These notes are for Ktor 3. The stn-jvm skills read the section they need.

## Implement

- The application is a module, `fun Application.module()`, that installs plugins and declares routes.
  - `EngineMain` loads it from `application.yaml` or `application.conf`, listed under `ktor.application.modules`.
  - `embeddedServer(Netty, port = ..., host = ..., module = Application::module)` starts it from `main`.
  - Tests install the same module.
- Install plugins for the concerns every route shares:
  - `ContentNegotiation` with `kotlinx.serialization` and `@Serializable` classes;
  - `StatusPages`, which maps exceptions to responses in one place;
  - `CallLogging`;
  - `Authentication`.
- Authentication: `install(Authentication) { apiKey { validate { key -> ... } } }`, with `io.ktor.server.auth.apikey.apiKey` from `ktor-server-auth-api-key` (Ktor 3.4 and newer), reads the `X-API-Key` header by default. The `bearer`, `basic` and `jwt` providers work the same way. Protected routes go inside `authenticate { }`.
- Settings come from the configuration file, `environment.config.property("app.auth.header").getString()`, which takes environment variables as `"$PORT:8080"` in YAML or `${?PORT}` in HOCON. The port and host are `ktor.deployment.port` and `ktor.deployment.host`.
- Route handlers are suspending functions on the engine's threads. Blocking calls (JDBC, blocking clients, files) go in `withContext(Dispatchers.IO)`.
- Resources that live as long as the application, such as clients and pools, are created in the module and closed when the application stops (`monitor.subscribe(ApplicationStopped) { ... }`).

## Test

- `testApplication { application { module() } }`, from `ktor-server-test-host`, runs the module without a network. Inside it, `client.get("/notes")` calls the routes. Inject test doubles as module parameters.
- A JSON client: `createClient { install(ContentNegotiation) { json() } }`, with `ktor-client-content-negotiation`.
- Coverage: Kover (`org.jetbrains.kotlinx.kover`) or JaCoCo, as the build applies.

## Build

- `./gradlew buildFatJar` (the `io.ktor.plugin` plugin) writes `build/libs/<name>-all.jar`. `./gradlew installDist` (the `application` plugin) writes the start script `build/install/<name>/bin/<name>`.
- Start with `EngineMain`: `java -jar build/libs/<name>-all.jar -host=127.0.0.1 -port=<port>`, or any setting as `-P:<key>=<value>`. With `embeddedServer`, the address is whatever the code reads, usually an environment variable.
- On `SIGTERM`, the JVM stops the engine and exits with 143.

## Review

- A blocking call in a route handler or plugin without `withContext(Dispatchers.IO)`: it holds an engine thread (finding).
- A protected route declared outside `authenticate { }` (finding).
- A `StatusPages` handler that answers with the exception's message or stack trace, which shows internals to clients.
- `CallLogging` or a custom log that writes headers or bodies holding credentials (finding).
- `CORS` with `anyHost()` and `allowCredentials = true` (finding).
