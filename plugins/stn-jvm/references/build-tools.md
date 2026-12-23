# Build tools

How the stn-jvm skills find the build of a component and run it. The build decides: use the first row that matches the files of the component, or of the directories above it up to the repository root.

| The build has | Build tool | Run | Test reports | Coverage report |
|---|---|---|---|---|
| `gradlew`, with `settings.gradle(.kts)` or `build.gradle(.kts)` | Gradle, through its wrapper | `./gradlew <tasks>` | `build/test-results/<test task>/` | JaCoCo: `build/reports/jacoco/<test task>/jacocoTestReport.xml`; Kover: `build/reports/kover/report.xml` |
| `build.gradle(.kts)` without `gradlew` | Gradle from the machine | `gradle <tasks>` | the same | the same |
| `mvnw`, with `pom.xml` | Maven, through its wrapper | `./mvnw -B <goals>` | `target/surefire-reports/`, and `target/failsafe-reports/` for integration tests | JaCoCo: `target/site/jacoco/jacoco.xml` |
| `pom.xml` without `mvnw` | Maven from the machine | `mvn -B <goals>` | the same | the same |

- Run the build from its root: the directory with `settings.gradle(.kts)`, or with the parent `pom.xml`. In a multi-project build, a component is one project, and its tasks take the project path: `./gradlew :services:api:test`, with the paths `./gradlew projects` lists. With Maven, build the module and the modules it needs: `./mvnw -B -pl services/api -am <goals>`. The paths in the table are relative to the component's project.
- The Java version is the toolchain of the build (`java { toolchain { languageVersion = JavaLanguageVersion.of(25) } }`, `kotlin { jvmToolchain(25) }`), `options.release`, or `maven.compiler.release` in the POM. Without one of them, it is the version in `.java-version`, `.sdkmanrc` or `.tool-versions`, or the base image of the `Dockerfile`. Gradle finds the JDKs installed on the machine, and `./gradlew javaToolchains` lists them. When the JDK the build needs is missing and the build does not provision it, stop and report the version needed.
- Gradle runs on the JDK of `JAVA_HOME`, or else on the `java` of the `PATH`, whatever the toolchain: Gradle 9 needs Java 17 or newer.
- Gradle downloads what the build declares into its user home (`~/.gradle`, or `GRADLE_USER_HOME`), and Maven into `~/.m2/repository`: that is the project's own setup. A plugin or dependency the build does not declare needs the user's approval: report the check as not run, with the change that would add it.
- Never change the build to make a check pass: no `-x <task>`, no `-DskipTests`, no `ignoreFailures`, no lower threshold.
- The Gradle daemon stays in the background between builds, by design: leave it. Never start the application with `bootRun`, `quarkusDev`, `run` or `spring-boot:run` for a smoke test: the application then runs under the build tool, out of reach of a stop by its process id.
- When the build has `gradle.lockfile` files, a resolved version that does not match the lock fails the build. A task that changes a dependency updates the lock with `./gradlew dependencies --write-locks`, or `--update-locks <group>:<name>`, and commits it with the code.
- When the build has `gradle/verification-metadata.xml`, Gradle checks the checksum of every artifact it resolves, and fails on one it does not list. A task that adds a dependency writes its entries with `./gradlew --write-verification-metadata sha256 help`, and commits them with the code after checking them.

## Sandboxed shells on macOS

A sandboxed shell, such as Claude Code's sandbox, lets commands write only in the working directory and a few other folders. Four things change for the JVM there, and each one shows by its message:

- `java` without `JAVA_HOME`, and `/usr/libexec/java_home`, look up the JDKs registered in `/Library/Java/JavaVirtualMachines` and `$HOME/Library/Java/JavaVirtualMachines`, and the sandbox blocks that lookup: they fail with `Unable to locate a Java Runtime`, though a JDK is installed. List those two folders, and run the build with `JAVA_HOME` set to the `Contents/Home` of a JDK it supports, such as `JAVA_HOME=$HOME/Library/Java/JavaVirtualMachines/<jdk>/Contents/Home ./gradlew build`. The `JAVA_VERSION` line of the `release` file in `Contents/Home` gives its version. Gradle's own search for toolchains fails the same way, with `Cannot find a Java installation on your machine ... matching: {languageVersion=<n>, ...}` when the toolchain is not the JDK Gradle runs on: point Gradle to it with `-Porg.gradle.java.installations.paths=<its Contents/Home>`.
- The JVM ignores `TMPDIR` on macOS: its temporary directory (`java.io.tmpdir`) is the user's folder under `/var/folders`, which the sandbox does not let it write. An embedded server then fails to start, as Tomcat does with `Unable to create tempDir. java.io.tmpdir is set to /var/folders/...`, and so do the tests that use `@TempDir` or start a server. Start the application with `-Djava.io.tmpdir="$TMPDIR"`. For the tests, add the option to `JAVA_TOOL_OPTIONS`, which every JVM the build starts reads, the test workers included, and keep the value the sandbox gave it: `JAVA_TOOL_OPTIONS="$JAVA_TOOL_OPTIONS -Djava.io.tmpdir=$TMPDIR" ./gradlew <tasks>`. The sandbox puts `-Djava.net.preferIPv4Stack=true` there, and without it the Gradle client fails with `Could not connect to the Gradle daemon`.
- The Kotlin compiler runs in a daemon of its own, which writes under `$HOME/Library/Application Support/kotlin/daemon`, and the sandbox blocks that. The build prints `e: java.nio.file.FileSystemException: ...kotlin/daemon/...: Operation not permitted` and `Compilation in Kotlin daemon has failed`, then compiles without it (`Using fallback strategy`). These lines are not compile errors: the result of the build decides. Pass `-Pkotlin.compiler.execution.strategy=in-process` to compile inside the Gradle daemon, without them.
- Gradle prints `Could not start the FSEvents stream`: it cannot watch the file system, which makes builds slower and changes nothing else.

Say in the result which of them you applied.
