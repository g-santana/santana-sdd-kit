---
name: test
description: JVM adapter for stn:test. It runs the unit, integration and end-to-end tests of a Java or Kotlin component with Gradle or Maven, stresses its concurrent code, and measures the coverage of the whole component and of the changed files. Use when an stn skill asks for the test adapter of a Java or Kotlin component.
argument-hint: <component path> <base> <changed files> <layer>
user-invocable: false
---

# JVM: test

Inputs: $ARGUMENTS. They are the component path (the repository root when empty), the base branch, the changed files and the layer.

Run the build from its root, as `${CLAUDE_PLUGIN_ROOT}/references/build-tools.md` says. Below:
- `<gradle>` is its runner, such as `./gradlew`, with the settings that the `Sandboxed shells on macOS` section of `build-tools.md` calls for;
- `<project>` is the Gradle path of the component's project, such as `:api`, or nothing in a single-project build;
- `<dir>` is that project's directory, relative to the root of the build.

Keep the logs and reports in a temporary directory outside the repository: `mktemp -d "${TMPDIR:-/tmp}/stn.XXXXXX"`, since a bare `mktemp -d` ignores `TMPDIR` on macOS. Shell variables do not survive between commands: note the directory and use its path.

## 1. Prepare

1. The JDK the build needs is installed (`build-tools.md`).
2. The test tasks of the layer: `test`, and the others the build declares, such as `integrationTest`. `<gradle> <project>:tasks --group verification` lists them.
3. The coverage tool the build applies:
   - the `jacoco` plugin, for Java and Kotlin;
   - Kover (`org.jetbrains.kotlinx.kover`), for Kotlin;
   - `quarkus-jacoco`, for `@QuarkusTest` tests (`${CLAUDE_PLUGIN_ROOT}/references/quarkus.md`).

   Its exclusions should include those of the `Coverage exclusions` section of `PATTERNS.md`, and `stn-coverage` applies them again. Without a coverage tool in the build, the coverage cannot be measured: report it, with the change that adds one, such as `jacoco` in the `plugins` block.
4. The tests that need services: Testcontainers, the framework's dev services, or tags such as `integration`. Run them in layer 1 when the services run locally (a container runtime, emulators) and are available, and in layer 2 against the real infrastructure. Report the ones you could not run.

## 2. Run the tests

With Gradle and JaCoCo:

```sh
<gradle> --init-script "<tmp>/coverage-xml.gradle" <project>:test <project>:jacocoTestReport --continue \
  > "<tmp>/gradle.txt" 2>&1
stn-tests <dir>/build/test-results/test
cp <dir>/build/reports/jacoco/test/jacocoTestReport.xml "<tmp>/coverage.xml"
```

The JaCoCo plugin writes only an HTML report by default. The init script turns on its XML report for this run, without changing the build. Write it into `<tmp>/coverage-xml.gradle`:

```groovy
allprojects {
    afterEvaluate {
        tasks.withType(JacocoReport).configureEach {
            reports.xml.required = true
        }
    }
}
```

- With Kover, run `<project>:koverXmlReport` instead of `<project>:jacocoTestReport`, without the init script, and copy `<dir>/build/reports/kover/report.xml`.
- With Maven, `./mvnw -B verify` runs the unit tests (Surefire) and the integration tests (Failsafe). The `jacoco-maven-plugin` that the POM configures writes `target/site/jacoco/jacoco.xml`. Count the tests with `stn-tests target/surefire-reports target/failsafe-reports`.
- Add the other test tasks of the layer, and pass their results folders (`<dir>/build/test-results/<task>`) to `stn-tests`. `--continue` runs every task even when one fails. Never add `-x`, `--tests` or `--fail-fast` to this run: they leave tests out.
- Copy the coverage report right away: the runs below rewrite it.
- `stn-tests` prints the tests run, passed, failed and skipped, and the start of each failure. A build that fails before its tests run, such as a compile error, fails the gate: report the first error of `gradle.txt`. Its results folder still holds the files of an earlier run, so count nothing from it.
- `gradle.txt` has the whole output. Report the deprecation warnings that point at the component's own code, and the JVM's warnings. One example is Mockito attaching its agent at run time (`Mockito is currently self-attaching`), which future JDKs will refuse.

Then stress the code that runs concurrently. The JVM has no race detector, so this run is the race check. Run each test that exercises concurrent code 20 times:

```sh
for i in $(seq 20); do <gradle> <project>:test --tests '<class>.<method>' ... --rerun -q || break; done
stn-tests <dir>/build/test-results/test
```

- Name each test by its method and its class, with the package from the `package` line of its file, since a Kotlin file may sit outside the folders of its package. Never use a pattern that matches others. A name that matches nothing fails with `No tests found for given includes`. Then check that the last run reports as many tests as names: Gradle keeps only the results of the last run.
- With Maven, loop over `./mvnw -B -q test -Dtest='<Class>#<method>' -Djacoco.skip=true`.
- A test that already repeats itself with `@RepeatedTest` needs one run.

## 3. Measure the coverage

From the repository root:

```sh
git diff --name-only --diff-filter=d origin/<base>...HEAD -- ':(glob)<component>/**/src/main/**/*.java' \
  ':(glob)<component>/**/src/main/**/*.kt' \
  | stn-coverage "<tmp>/coverage.xml" --root <component> --changed - --exclude '<glob>' ...
```

- For a component at the root, drop `<component>/` from the pathspecs. They select the main sources, so test sources stay out with no exclusions to write.
- A component that spans several Gradle projects gets one report from each: pass them all.
- `stn-coverage` finds each class of a report by the `package` that its source file declares, so Kotlin files outside the folders of their package resolve too. It counts lines, and fails when either measure is below 90%. Add `--list` to see the least covered files.
- A changed file with no executable code, such as an interface with only abstract methods or a file of constants, may be missing from the report: pass it with `--no-code`. Any other changed file the report lacks is in a project the run did not cover, or no test loads it.

## 4. Count the new tests

New tests are the test methods the branch adds, plus the cases it adds to parameterized tests. Count the methods with `git diff origin/<base>...HEAD -- '*.java' '*.kt' | grep -cE '^\+\s*@(Test|ParameterizedTest|RepeatedTest|TestFactory)\b'`, and the cases from the same diff.

## Result

- The commands run, and the totals from `stn-tests`.
- The race check: the stress runs and their result. The JVM has no race detector.
- The coverage of the whole component and of the changed files from `stn-coverage`, and the exclusions applied.
- For each failure, the test and the start of its output.
- The tests that need services and did not run, and why.

Remove the temporary directory when the caller has what it needs.
