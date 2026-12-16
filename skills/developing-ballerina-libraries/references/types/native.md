# Native library (Ballerina + Java)

Builds on [pure](pure.md). Adds a `native/` Gradle submodule with Java runtime code.

- Submodules add `:<name>-native`, often `:checkstyle` (`build-config/checkstyle`) and sometimes `:<name>-test-utils`.
- Ballerina calls Java through `@java:Method` externals (`natives.bal`, `utils.bal`); Java uses `io.ballerina.runtime.api.*`.
- `ballerina/build.gradle` makes `build` and `test` depend on `:<name>-native:build`. Third-party jars go to `ballerina/lib/` via `externalJars`.
- `build-config/resources/Ballerina.toml` lists `[[platform.javaNN.dependency]]` jars (native jar plus `./lib/*`) and `graalvmCompatible = true`. Edit the template, not the generated file.
- Quality gates: checkstyle and spotbugs (`spotbugs-exclude.xml`). Java unit tests in `native/src/test`, heavy test servers in `test-utils/`.
- GraalVM: reflection/resource config in `native/src/main/resources/META-INF/native-image/io.ballerina.stdlib/<name>-native/`. Update it when adding reflective access.
- Watch for: shared pooled resources, executor and thread leaks, close/stop ordering, happens-before, back-pressure; typed Ballerina errors instead of panics or `ClassCastException`.
- Handwritten connectors (`module-ballerinax-*`) follow this type; tests often need Docker (`docker compose`) servers.
