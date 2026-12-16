# Build and test

All Ballerina library repos are Gradle multi-projects. `ballerina/` is built by the in-house plugin `io.ballerina.plugin`, which downloads a Ballerina distribution and runs `bal pack` / `bal test --sticky`.

## Prerequisites

- Environment variables `packageUser` and `packagePAT` (a GitHub PAT with `read:packages`). Without them dependency resolution fails. Never print or commit them.
- JDK: differs by repo (21 or 25). Check the repo README; CI derives it from the Ballerina lang version.
- Docker for libraries whose tests need a server (kafka, rabbitmq, some http tests).

## Commands (run from the repo root)

| Goal | Command |
|---|---|
| Full build with tests, checkstyle, spotbugs, plugin tests, examples | `./gradlew clean build` |
| Build without tests | `./gradlew clean build -x test` |
| Tests only | `./gradlew clean test` |
| Test groups | `./gradlew clean test -Pgroups=a,b` (exclude with `-Pdisable=a`) |
| Debug Ballerina tests | `-Pdebug=<port>` |
| Debug Java natives | `-PbalJavaDebug=<port>` |
| GraalVM tests | `-PbalGraalVMTest` |
| Parallel tests | `-PbalParallelTest` |
| Use a Docker Ballerina image | `-PbuildUsingDocker=<tag\|nightly>` |
| Skip a submodule | `-x :<name>-examples:build`, `-x :<name>-compiler-plugin-tests:test` |
| Publish to local Maven | `./gradlew clean build publishToMavenLocal` |
| Push bala to local Ballerina repo | `./gradlew clean build -PpublishToLocalCentral=true` |

Submodule names come from `settings.gradle`: `:<name>-ballerina`, `-native`, `-compiler-plugin`, `-compiler-plugin-tests`, `-ballerina-tests`, `-examples`, `-test-utils`. Use `./gradlew :<name>-ballerina:test` to run one submodule.

CI runs `./gradlew build -x test`, then `./gradlew test`, on Ubuntu and Windows. Required checks: `Build on Ubuntu`, `Build on Windows`, `codecov/project` (>= 80% coverage).

## Running a single Ballerina test

After a Gradle build has produced the runtime under `target/`, you may run `bal test --tests <name>` inside the package (`ballerina/` or a `ballerina-tests/<suite>/`). Treat this as diagnosis only; the Gradle result is the one that counts.

## Local dependency recipes

No single documented recipe exists; these are the working ones.

- **Java/Gradle dependency**: in the dependency repo run `./gradlew clean build publishToMavenLocal`; in the dependent repo set the matching version in `gradle.properties` (repos list `mavenLocal()` first).
- **Ballerina package**: build the dependency with `-PpublishToLocalCentral=true`, then reference it with `repository = "local"` in the consumer's `[[dependency]]`. Connector `examples/build.sh` does `bal pack && bal push --repository=local`.
- Do not commit these local version or repository changes.

## Quality gates to expect

Checkstyle and spotbugs on Java (`native`, `compiler-plugin`); coverage >= 80%; `bal scan` (informational); a GraalVM check on PRs (label `Skip GraalVM Check` skips it). There is no documented `--offline` convention.
