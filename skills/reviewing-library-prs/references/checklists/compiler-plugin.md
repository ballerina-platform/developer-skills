# Compiler plugin checklist

- Diagnostic codes are stable; a code is not renamed, reused or re-meant. Locations point at the offending node ("keeps the original argument's location").
- Every new or changed rule has a valid and an invalid fixture under `compiler-plugin-tests/src/test/resources/ballerina_sources/`, asserting the diagnostic code and location. Both directions: what the Spec says is rejected is rejected, and nothing valid is rejected.
- The compile-time validation table of the Spec lists every code; new codes are added with their condition. Codes defined but never reported are findings.
- `bal scan` rules (`rules.json`) and their docs updated together.
- `CompilerPlugin.toml` template and jar paths intact; `build.dependsOn`/`test.dependsOn` for the plugin submodule unchanged or justified.
- Tests that need the plugin active live in `ballerina-tests/` or `compiler-plugin-tests/`, not `ballerina/tests`.
- GraphQL: changes to `commons` or `compiler` packages require updating the GraphQL version in graphql-tools and ballerina-dev-tools (template checklist items).
- http: check the impact on OpenAPI generation (`bal openapi` reads service types).
