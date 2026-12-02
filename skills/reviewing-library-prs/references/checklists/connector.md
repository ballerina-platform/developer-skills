# Connector checklist (`module-ballerinax-*`)

**Generated connectors:** the OpenAPI definition is the Spec.
- Changes are made in the sanitised OpenAPI and documented in `docs/spec/sanitations.md` (or `Sanitations.md`); generated client code is not hand-edited.
- Regenerated code diffs are explained (record renames are breaking).
- `Ballerina.toml` keywords (`Vendor/`, `Area/`, one `Name/`, `Type/Connector`) and `icon.png` intact; README has Overview and Key features.
- Tests run against the mock service derived from the OAS, not a live service.
- Examples compile (`examples/build.sh`).

**Handwritten connectors:**
- As native checklist; plus authentication, connection and retry settings validated at init.
- Dependency and CVE bumps (SDK, Debezium, Confluent, ...) in both `gradle.properties` and the TOML template; the security scan is green; CDC and others tested under GraalVM.
- Tests need real servers (Docker compose); the Windows job may skip them: check Linux results.
- No `docs/spec` in some repos: docs are README, `Package.md` and examples; check them for the changed behaviour.
- Observability tags and trigger/UI metadata resources updated when behaviour changes.
