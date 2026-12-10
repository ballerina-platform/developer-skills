# Common checklist (all library types)

**Process**
- PR title follows Conventional Commits (a `nit`-level `process` finding at most when it does not: the libraries historically used free-form titles, so never block on it); description follows the repo template; Purpose explains why; linked issue is present (`Fixes: ballerina-platform/ballerina-library#N`); follow-ups for out-of-scope work are filed and listed.
- Checklist ticks are true. N/A items are struck through with a specific reason. Open items that apply are called out.
- CI is green or each failure is explained. Note required checks: `Build on Ubuntu`, `Build on Windows`, `codecov/project` (>= 80%), GraalVM, `bal scan`, security scan.

**Behaviour and compatibility**
- Every user-visible behaviour change is listed in the PR ("Behaviour change") and in `changelog.md` under `Changed` (or `Breaking Changes`). Silent changes of defaults, error types, status codes or output are the most common review finding.
- Public API is backward compatible (record fields, defaults, error types, function signatures) or the break is flagged (`!` in title, changelog, description).
- Config is validated at init and returns a typed error, not a panic or `ClassCastException`. Boundary and sentinel values (`0`, `-1`, `()`, empty, negative, out of range) are handled.
- Errors: no panics where an error should be returned; the specified error type is used; messages are not double-prefixed.

**Comments**
- Public functions, methods, types, record fields and classes (Ballerina and Java) have doc comments. Missing doc comments on public symbols are a `docs` finding.
- Inline comments that restate the code, commented-out code, history comments ("added for #123") and TODOs without an issue link are `style` findings. Where code is hard to follow, ask for simplification first, then a comment that explains why.

**Spec and docs**
- Spec updated in the same PR when behaviour is added or changed; rule numbering and section numbers stay stable; `_Updated_` date adjusted. A change that contradicts the Spec needs a BEP/proposal first. A pure fix toward the Spec needs no Spec change.
- Doc comments match behaviour; `@since` equals the release version; README and examples still compile and are correct.
- Changelog bullet links the issue and sits in the right section.

**Tests**
- New or changed behaviour has happy-path and negative tests. A regression test fails without the fix. Assertions are not weakened on all platforms to hide a platform-specific race. No shared fixed ports between parallel tests. Time-bounded assertions where hangs are possible.

**Generated and build files**
- No hand-edits to generated `Ballerina.toml`, `CompilerPlugin.toml`, `BalTool.toml`, `BallerinaTest.toml` (templates under `build-config/resources`). `Dependencies.toml` changes are intended and regenerated in every test package. Dependency and CVE bumps change both `gradle.properties` and the TOML template, and pass the security scan. No local-dependency overrides or credentials.

**Cross-platform**
- Windows path separators, quoting and TOML escaping; no `lastIndexOf('.')` without a `-1` check; line endings.
