# Troubleshooting

| Symptom | Likely cause and action |
|---|---|
| Cannot resolve `io.ballerina.plugin` or stdlib artifacts | `packageUser` / `packagePAT` missing or PAT lacks `read:packages`. Ask the user to set them. |
| Wrong Java version errors | Repo JDK differs (21 vs 25). Check README; set `JAVA_HOME`. |
| Tests need a server and fail to connect | Docker not running; kafka/rabbitmq start compose stacks in Gradle (`startKafkaServer`). Windows jobs skip these (`-x test`). |
| `Ballerina.toml` / `CompilerPlugin.toml` edits vanish | They are generated. Edit `build-config/resources/*`. |
| `Dependencies.toml` diff after build | Expected; the build updates it. Commit it only if the change is intended; never hand-edit. |
| Tests pass with `bal test` but fail in Gradle | Gradle uses the pinned runtime in `target/ballerina-runtime` and `--sticky`. Trust Gradle; check `ballerinaLangVersion`. |
| Compiler-plugin behaviour not seen in `ballerina/tests` | Plugin tests that need the plugin active live in `ballerina-tests/` or `compiler-plugin-tests/`. Rebuild the plugin submodule first. |
| Checkstyle/spotbugs failure | Fix in `native/` or `compiler-plugin/`; exclusions go in `spotbugs-exclude.xml`, only with justification. |
| Flaky test on Windows only | Do not weaken assertions on all platforms. Fix the race, or mark `disabledOnWindows` with an issue reference. |
| Port collisions between tests | Use unique ports per test suite. |
| Coverage below 80% | Add tests for new branches; check `codecov.yml` ignore rules. |
| Build works locally, GraalVM check fails | Missing reflection config under `META-INF/native-image`; see the official `making-graalvm-compatible` skill. |

For a hard bug, reproduce with the smallest failing test first, then fix.
