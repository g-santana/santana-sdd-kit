# Quarkus

For components built on Quarkus: the `io.quarkus` Gradle plugin or the `quarkus-maven-plugin`, with `io.quarkus` dependencies. These notes are for Quarkus 4, which needs Java 21 and Gradle 9.6 or newer, and uses Jackson 3, Vert.x 5 and Hibernate ORM 8. Check the version in the build: on Quarkus 3, follow the code the component already has. The stn-jvm skills read the section they need.

## Implement

- Use extensions, not plain libraries: `quarkus-rest` with `quarkus-rest-jackson` for REST endpoints, `quarkus-hibernate-validator`, `quarkus-smallrye-health`, `quarkus-rest-client`. `./gradlew addExtension --extensions=<name>` or `./mvnw quarkus:add-extension -Dextensions=<name>` adds one, with the user's approval like any dependency.
- Beans are `@ApplicationScoped`, injected through the constructor. Quarkus wires them at build time, so it can see everything it injects: avoid private fields as injection points, and reflection the build cannot see.
- Settings live in an interface annotated `@ConfigMapping(prefix = "app")`, checked with Jakarta constraints. Profiles in `application.properties` use the `%dev.`, `%test.` and `%prod.` prefixes. Environment variables follow the MicroProfile Config rules: `APP_AUTH_HEADER` sets `app.auth.header`.
- REST resources are `@Path` classes, which return their type or `RestResponse<T>`. An `@ServerExceptionMapper` maps the exceptions. Quarkus REST picks the thread from the method's signature:
  - A method that returns `Uni` or `Multi` runs on the event loop, and must not block.
  - Any other method runs on a worker thread.
  - `@Blocking`, `@NonBlocking` and `@RunOnVirtualThread` override the choice.
- Request filters are methods annotated `@ServerRequestFilter`, which run before the resource method, or before routing with `preMatching = true`.
- JSON is Jackson 3 (`tools.jackson.databind`), with the annotations still in `com.fasterxml.jackson.annotation`. Customize it with an `io.quarkus.jackson.JsonMapperBuilderCustomizer` bean, which replaced `ObjectMapperCustomizer`, and inject the `JsonMapper` that Quarkus builds.

## Test

- `@QuarkusTest` (`io.quarkus.test.junit`, from `quarkus-junit`, the new name of `quarkus-junit5`) starts the application once for the test classes that share its profile. It listens on port 8081, set by `quarkus.http.test-port`, where 0 picks a free port, and tests talk to it over HTTP with REST Assured.
- `@InjectMock`, from `quarkus-junit-mockito`, replaces a bean with a Mockito mock. `@TestProfile` gives a test class its own configuration, at the cost of a restart.
- `@QuarkusIntegrationTest` runs against the built artifact: the jar, the container or the native image.
- Coverage of `@QuarkusTest` tests comes from the `quarkus-jacoco` extension. It writes `jacoco.xml` into `quarkus.jacoco.report-location`, which defaults to `target/jacoco-report` relative to the module: find the report after the tests with `find . -path '*jacoco-report/jacoco.xml'`.

## Build

- `./gradlew quarkusBuild` writes the application into `build/quarkus-app/`, and Maven into `target/quarkus-app/`. Start it with `java -jar build/quarkus-app/quarkus-run.jar`. The whole folder is the application: the jar does not run alone.
- Start: `java -Dquarkus.http.host=127.0.0.1 -Dquarkus.http.port=<port> -jar build/quarkus-app/quarkus-run.jar`. The production profile listens on `0.0.0.0:8080` by default. With `quarkus-smallrye-health`, it is ready when `GET /q/health/ready` answers 200. Without it, wait for the port.

## Review

- A blocking call on the event loop: in a method that returns `Uni` or `Multi`, in one marked `@NonBlocking`, or in a Vert.x route. It stalls every request (finding).
- Mutable state in an `@ApplicationScoped` bean that requests change without synchronization (finding).
- An endpoint without `@RolesAllowed`, `@Authenticated` or a `quarkus.http.auth.permission.*` rule where the specs require authentication (finding).
- Settings meant for development reachable in the production profile: a `%dev` value with no `%prod` counterpart, or authentication turned off.
- `quarkus.http.cors` allowing every origin with credentials (finding).
