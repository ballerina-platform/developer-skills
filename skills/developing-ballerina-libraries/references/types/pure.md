# Pure Ballerina library

Only Ballerina sources, no Java.

- Gradle submodules: `:<name>-ballerina` (`ballerina/`), `:<name>-examples` (`examples/`).
- Source and tests: `ballerina/*.bal`, `ballerina/tests/*.bal` (`import ballerina/test`).
- Generated: `ballerina/Ballerina.toml` from `build-config/resources/Ballerina.toml`.
- Coverage is scoped by `testCoverageParam` in `ballerina/build.gradle`.
- Examples: each example is its own package; add it to the `examples` list in `examples/build.gradle`.
- No checkstyle or spotbugs. Still run the GraalVM check if the library is marked `graalvmCompatible`.
