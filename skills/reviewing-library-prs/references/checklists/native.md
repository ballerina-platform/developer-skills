# Native (Java) checklist

- **Concurrency and lifecycle:** shared pooled resources between listeners/clients; per-listener executors or threads that leak; mutate-and-restore of shared fields (races); happens-before (volatile/atomic, safe publication); order of close/stop/idle-timeout and of completing futures; calls on objects never started or started twice.
- **Resources:** buffers released on all paths including errors; back-pressure and read suspension; no unbounded buffering without a documented trade-off.
- **Errors:** Java exceptions are converted to the specified Ballerina error type; no `ClassCastException` from unchecked config values; no swallowed exceptions.
- **Interop:** `@java:Method` externals match signatures; types converted correctly (units, decimal vs float, rounding, clamping); `module-info.java` and `native/build.gradle` updated for new dependencies; jar paths in `build-config/resources/Ballerina.toml`.
- **GraalVM:** new reflection or resources registered under `META-INF/native-image`; the GraalVM check passes.
- **Quality gates:** checkstyle and spotbugs pass; suppressions in `spotbugs-exclude.xml` are justified.
- **Tests:** Java unit tests in `native/src/test` for non-trivial logic; heavy servers in `test-utils`.
