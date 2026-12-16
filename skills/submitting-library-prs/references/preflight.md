# Pre-flight

Do each check, record the result, and carry the outcome into the PR checklist.

| Check | How | Checklist item |
|---|---|---|
| **Linked issue** | Find the issue from the branch name, commits or the user. Library work is tracked in `ballerina-platform/ballerina-library`. If none exists, ask the user; offer to draft one (do not create it). | Linked to an issue |
| **Build** | `./gradlew clean build` passed on the final commit (use `developing-ballerina-libraries`). `bal build`/`bal test` alone do not count. Note any skipped submodules or `-x` flags honestly. | (body: Build) |
| **Tests** | New or changed behaviour has tests; regression tests fail without the fix; coverage stays >= 80%. | Added tests |
| **Changelog** | `changelog.md` (or `CHANGELOG.md`) has a bullet under the repo's in-progress heading (`## [Unreleased]`, `## Unreleased`, or the heading of the version in `gradle.properties`, as in http; create `## [Unreleased]` only if none exists) in the right section (`Added`, `Changed`, `Fixed`, `Removed`, `Breaking Changes`) that links the issue. Behaviour flips go under `Changed`. Not needed for pure CI or test-only changes: mark N/A with reason. | Updated the changelog |
| **Spec impact** | If the library has a Spec and the change touches behaviour, run `analyzing-spec-gaps` in PR mode. A Spec change must be in this PR with happy-path and negative rule tests. A behaviour change that contradicts the Spec needs a BEP/proposal first: stop and tell the user. A pure fix toward the Spec needs no Spec update. | Updated the spec |
| **Native image** | If Java, reflection or resources changed, check `META-INF/native-image` config and run `-PbalGraalVMTest` where practical. No native changes: N/A. | Checked native-image compatibility |
| **Other template items** | e.g. http: "Checked the impact on OpenAPI generation"; graphql: no changes to `commons`/`compiler` packages, or the downstream version updates. Check each against the diff. | as in the template |
| **Generated files** | The diff has no hand-edits to `Ballerina.toml`, `CompilerPlugin.toml`, `BalTool.toml`, `BallerinaTest.toml`; `Dependencies.toml` changes are intended; no local version or repository overrides. | (blocker) |
| **Secrets and noise** | No credentials, `.env`, `.spec-gap/`, `.spec-author/`, `.pr-draft/`, `.pr-review/`, scratch files. Inline comments added by the change only explain why, never what; every new public symbol has a doc comment (see `developing-ballerina-libraries` code-comments.md). | (blocker) |

A blocker stops the preparation until fixed or the user decides. Everything else that is not satisfied stays an unticked, un-struck item and is reported to the user.
