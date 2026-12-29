# Spring Boot

For components built on Spring Boot: the `org.springframework.boot` Gradle plugin, the `spring-boot-starter-parent` POM, or `spring-boot-*` dependencies. These notes are for Spring Boot 4, on Spring Framework 7, Jakarta EE 11 and Jackson 3. Check the version in the build: on Spring Boot 3, follow the code the component already has. The stn-jvm skills read the section they need.

## Implement

- Spring Boot 4 splits its auto-configuration into modules, one per technology. The starters are named for it, such as `spring-boot-starter-webmvc` (which replaces `spring-boot-starter-web`), `spring-boot-starter-webflux`, `spring-boot-starter-restclient`, `spring-boot-starter-data-jpa` and `spring-boot-starter-security`. Each has a test starter, such as `spring-boot-starter-webmvc-test`, which brings `spring-boot-starter-test`. A technology works only with its starter.
- Inject through the constructor: one constructor, without `@Autowired`. Beans are singletons that every request shares, so their fields are final and their state is safe for concurrent use.
- Settings live in a record annotated `@ConfigurationProperties("app.auth")` and `@Validated`, checked with Jakarta constraints, and registered with `@ConfigurationPropertiesScan` or `@EnableConfigurationProperties`. Do not scatter `@Value` through the code. Environment variables bind by relaxed binding: `APP_AUTH_HEADER` sets `app.auth.header`, and `API_KEY_HASHES` sets `api.key-hashes`.
- The address and port are `server.address` and `server.port`. Set them on the command line (`--server.port=8081`) or through the environment (`SERVER_PORT`).
- Errors are RFC 9457 problem details:
  - `spring.mvc.problemdetails.enabled=true` renders Spring MVC's own exceptions and `ResponseStatusException` as `application/problem+json`. It is off by default.
  - A `@RestControllerAdvice` that returns `ProblemDetail` maps the domain exceptions in one place.
  - A servlet filter runs before Spring MVC, so it writes its own error body.
- Filters: a `OncePerRequestFilter` registered through a `FilterRegistrationBean` applies to the URL patterns of the registration. As a `@Component`, it applies to every request.
- JSON is Jackson 3. The package is `tools.jackson.databind`, and the auto-configured bean is a `JsonMapper`. The annotations stay in `com.fasterxml.jackson.annotation`. Jackson 2's `com.fasterxml.jackson.databind.ObjectMapper` is on the classpath only with the deprecated `spring-boot-jackson2` module.
- Logging goes through SLF4J and Logback. `logging.structured.format.console` set to `ecs`, `gelf` or `logstash` writes JSON lines, with the key-value pairs of the fluent API as fields.
- `spring.threads.virtual.enabled=true` runs requests and `@Async` tasks on virtual threads. It is off by default.
- HTTP clients are `RestClient` or `WebClient`, built from the auto-configured builder, with `spring.http.clients.connect-timeout` and `spring.http.clients.read-timeout` set. Spring Boot 4.2 deprecates its `RestTemplate` support in favor of `RestClient`.
- Data comes through Spring Data repositories or `JdbcClient`. Spring applies `@Transactional` through a proxy: put it on a public method of a bean, called from another bean. A call from the same class, or to a private method, runs without a transaction.

## Test

- Test annotations live in the module of their technology:
  - `@WebMvcTest` and `@AutoConfigureMockMvc` are in `org.springframework.boot.webmvc.test.autoconfigure`.
  - `@SpringBootTest` and `@LocalServerPort` are in `org.springframework.boot.test.context` and `org.springframework.boot.test.web.server`.
  - `TestRestTemplate` is in `org.springframework.boot.resttestclient`.
  - Mocks are `@MockitoBean` and `@MockitoSpyBean` (`org.springframework.test.context.bean.override.mockito`), on fields of the test class. `@MockBean` and `@SpyBean` are gone.
- `@SpringBootTest` with `@AutoConfigureMockMvc` tests the whole application, filters included, through `MockMvcTester` (`org.springframework.test.web.servlet.assertj`). Its assertions read `assertThat(mvc.get().uri("/todos")).hasStatusOk()`, and `.exchange()` gives the result to inspect. `@WebMvcTest(TodoController.class)` loads only the web layer, and needs `@Import` for the beans the controller uses.
- `@SpringBootTest(webEnvironment = RANDOM_PORT)` starts the server on a free port, for tests that need the real HTTP stack. Call it with `RestTestClient` (`@AutoConfigureRestTestClient`), or with `TestRestTemplate` (`@AutoConfigureTestRestTemplate`), which 4.2 deprecates.
- Give a test its properties with `@SpringBootTest(properties = "...")` or `@DynamicPropertySource`. Spring caches one context per configuration, so a test with other properties starts another context: group the tests that share them.
- Logs: `@ExtendWith(OutputCaptureExtension.class)`, with a `CapturedOutput` parameter.
- Services: Testcontainers 2, with `@ServiceConnection` on the container (`spring-boot-testcontainers`).

## Build

- `./gradlew bootJar` writes the executable jar `build/libs/<name>-<version>.jar`. The `-plain.jar` next to it comes from the `jar` task, and does not start. Maven's `./mvnw -B package` writes `target/<artifactId>-<version>.jar`.
- Start: `java -jar <jar> --server.address=127.0.0.1 --server.port=<port>`, with the other settings as `--name=value` arguments or environment variables. With Actuator, it is ready when `GET /actuator/health` answers 200 with `"status":"UP"`. The path moves with `management.endpoints.web.base-path`. Without Actuator, wait for the port.
- On `SIGTERM`, the server shuts down gracefully, since `server.shutdown=graceful` is the default, with 30 seconds per phase. The JVM then exits with 143.
- A start that fails logs `APPLICATION FAILED TO START` with the cause, and exits with 1.

## Review

- Actuator endpoints exposed beyond `health`, such as `management.endpoints.web.exposure.include=*`, without authentication or on the public port (finding). `env`, `configprops`, `heapdump` and `loggers` leak secrets or change the running application.
- `management.endpoint.health.show-details=always` on a public port.
- A request body bound to a JPA entity, or to a class with fields the client must not set: mass assignment (finding).
- A missing `@Valid` on a request body, or a missing `@Validated` on a settings record that has constraints.
- `spring.web.error.include-stacktrace` or `spring.web.error.include-message` set to `always` (finding). These were `server.error.*` before Spring Boot 4.
- CORS with every origin (`allowedOriginPatterns("*")`) and `allowCredentials(true)` (finding).
- With Spring Security, any of these (finding):
  - CSRF turned off where the application authenticates with cookies or sessions;
  - request matchers in an order that lets a broader `permitAll()` win;
  - a method rule, such as `@PreAuthorize`, missing where the specs require it.
- Field injection, or mutable state in a singleton bean that requests change without synchronization (finding).
- `@Transactional` on a private method, or called from its own class: it runs without a transaction.
- `@Async` or scheduled work on an executor without a bound.
- `spring.jpa.open-in-view`, on by default: lazy loading while the response is written hides N+1 queries.
- `server.request.header.forwarded.strategy` (`server.forward-headers-strategy` before 4.2) trusting `X-Forwarded-*` where no proxy strips the headers that clients send: clients choose their own address and scheme (finding when that decides access).
