---
name: developing-ballerina-libraries
description: Use when working in a Ballerina library repository (module-ballerina-*, module-ballerinax-*, *-tools) to build, test, debug, or make a code change. Covers detecting the library's implementation type, the correct Gradle wrapper commands, writing tests and rule tests, examples, docs and changelog. Triggers on "build this library", "run the tests", "gradle build failed", "add a feature/fix a bug in this Ballerina package", "add tests for this spec section".
---

# Developing Ballerina libraries

Work in a Ballerina library repo without breaking its build conventions. Other skills in this set (spec gaps, PRs, reviews) rely on the rules here.


**Paths.** `<skill-dir>` is the directory containing this SKILL.md. `scripts/...` and `references/...` are relative to it; every other path (`docs/spec/spec.md`, `.spec-gap/`, ...) is relative to the library repository root. Run scripts from the repository root as `python3 <skill-dir>/scripts/<name>.py`.

**Worktree.** Work in a separate git worktree by default, never in the user's own checkout; see [worktrees.md](references/worktrees.md).

## Hard rules

1. **Build and test with the Gradle wrapper** (`./gradlew ...`). Use `bal build` / `bal test` inside `ballerina/` only to run one test or diagnose a failure.
2. **`./gradlew clean build` must pass locally before anything is pushed.** If it cannot run (missing credentials, no Docker), say so; do not claim it passed.
3. **Never edit generated files.** `Ballerina.toml`, `CompilerPlugin.toml`, `BalTool.toml`, `BallerinaTest.toml` are generated from `build-config/resources/*` (tools: `config/resources/*`). `Dependencies.toml` is updated by the build. Edit the template.
4. **A behaviour change needs the Spec updated** (`docs/spec/spec.md`) **and rule tests** (see below) unless it fixes a gap against the existing Spec.
5. **Comments:** write self-explanatory code; simplify unclear code before commenting; comment only the why. Every public function, method and type (Ballerina and Java) must have a doc comment. See [code-comments.md](references/code-comments.md).
6. Do not push, open PRs or file issues from this skill. Use `submitting-library-prs`.

## Step 1: Orient

Run `python3 <skill-dir>/scripts/detect_type.py <repo-root>` (path relative to this skill). It prints JSON: implementation type, category hint (`category_hint`), Gradle submodules, and which spec, examples and test directories exist. Then read the matching file:

| Implementation type | Reference |
|---|---|
| `pure` | [types/pure.md](references/types/pure.md) |
| `native` | [types/native.md](references/types/native.md) |
| `compiler-plugin` | [types/compiler-plugin.md](references/types/compiler-plugin.md) |
| `tool` | [types/tool.md](references/types/tool.md) |

Types build on each other: native = pure + Java, compiler-plugin = native + plugin. Read the lower-level files too when relevant.

If `category_hint` is `generated-connector`, stop here for spec questions (its spec is the OpenAPI definition) and use the official `generating-connectors` skill for regeneration.

## Step 2: Build and test

Read [build-and-test.md](references/build-and-test.md) for the exact commands, prerequisites (`packageUser`/`packagePAT`, JDK, Docker) and local-dependency recipes. Start with the narrowest command that answers your question; finish with the full build.

## Step 3: Make the change

Read [change-workflow.md](references/change-workflow.md): code, tests, examples, docs, changelog, in order. For writing tests that back a Spec rule, read [spec-rule-tests.md](references/spec-rule-tests.md).

## Step 4: When something fails

Read [troubleshooting.md](references/troubleshooting.md).

## Report back

State: implementation type, commands run and their result (pass/fail, not assumed), files changed, and anything you could not verify.
