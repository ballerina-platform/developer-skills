# Change workflow

Do these in order. Skip an item only when it does not apply, and say why in your report.

1. **Find the issue.** Library work is tracked in `ballerina-platform/ballerina-library` with a `module/<name>` label. Note the number; the changelog and PR link to it.
2. **Check the Spec.** Read the relevant section of `docs/spec/spec.md`.
   - Change adds or alters described behaviour: update the Spec in the same change, and write rule tests.
   - Change fixes behaviour that contradicts the Spec: no Spec update needed.
   - Change contradicts the Spec and is intended: stop. A BEP or proposal must come first; tell the user.
3. **Implement** in the right place (see the type file): Ballerina sources in `ballerina/`, Java in `native/`, diagnostics in `compiler-plugin/`.
4. **Write tests.** Ballerina tests in `ballerina/tests/` or `ballerina-tests/<suite>/tests/`; Java tests in `native/src/test`, `compiler-plugin-tests/`. Regression tests must fail without the fix. Avoid fixed ports shared with other tests. Keep coverage >= 80%.
5. **Examples.** If user-facing behaviour changed, update or add `examples/` (the example list in `examples/build.gradle` must include any new example).
6. **Docs.** Add doc comments to every new or changed public symbol and keep `@since` correct ([code-comments.md](code-comments.md)); delete inline comments that only narrate code. Update `ballerina/README.md`, `Module.md`, and the Spec.
7. **Changelog.** Add a bullet under the repo's in-progress heading (`## [Unreleased]`, `## Unreleased`, or the heading for the version in `gradle.properties`, as http does; create `## [Unreleased]` only if there is none) in `changelog.md` (`CHANGELOG.md` in some repos), in `### Added` / `Changed` / `Fixed` / `Removed` / `Breaking Changes`. Each bullet links the issue: `- [Description](https://github.com/ballerina-platform/ballerina-library/issues/N)`. Behaviour flips go under `Changed`.
8. **Native image.** If Java or reflection changed, check `native/src/main/resources/META-INF/native-image/` and run `-PbalGraalVMTest` where practical.
9. **Dependency or CVE bumps.** Update both `gradle.properties` and the `build-config/resources` template, rebuild so `Dependencies.toml` regenerates in every test package, and confirm the security scan.
10. **Run `./gradlew clean build`.** It must pass before the work is handed to `submitting-library-prs`.

Commit messages and PR titles are the job of `submitting-library-prs`.
