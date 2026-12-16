# Tool (bal CLI extension)

Repo name `<x>-tools`. The Ballerina package (`<x>-tool/`, package `tool.<id>`) is nearly empty; the implementation is Java.

- Submodules: a CLI module (`<x>-cli`, picocli `BLauncherCmd`), generators/core modules, the tool package, and `config/checkstyle`. There is no `ballerina/` directory.
- Wiring: `BalTool.toml` (`[tool] id`, `[[dependency]] path` to the CLI jar), generated from `config/resources/*` by `updateTomlFiles`. Edit the templates.
- Tests: TestNG in the CLI module, comparing generated output to expected files under `src/test/resources` (`expectedGenCode`, `expectedSchemas`, ...). Update expected files deliberately and review the diff.
- Follow the CLI design guide (`ballerina-library/docs/cli-tool-design-guide.md`) for options and messages.
- Commands: `./gradlew clean build`, `clean test`, `clean build -x test`, `publishToMavenLocal`.
- Most tools have no Spec yet (`README.md` documents commands). Spec-gap analysis does not run without a Spec; use `authoring-library-specs`.
- Cross-platform: Windows path separators and TOML escaping have caused review comments.
- PR templates here are WSO2-style (Purpose, Goals, Approach, Release note, ...); `submitting-library-prs` follows whatever the repo has.
