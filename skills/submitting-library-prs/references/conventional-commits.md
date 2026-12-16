# Conventional Commits for this repo

The libraries do not use Conventional Commits historically; this skill does, on purpose (see the squash-merge rule in SKILL.md). `scripts/check_title.py` enforces the mechanical parts.

## Format

`type(scope)!: subject`

- **type**: one of `feat`, `fix`, `docs`, `test`, `refactor`, `perf`, `build`, `ci`, `chore`.
- **scope** (optional): lowercase. Each repo is one package, so the package name adds nothing; use the area or layer: `listener`, `client`, `compiler-plugin`, `native`, `spec`, `examples`, `deps`.
- **`!`** marks a breaking change. Also put a `BREAKING CHANGE: <what and migration>` paragraph in the commit body and PR description, and a `Breaking Changes` entry in the changelog.
- **subject**: imperative mood ("add", "fix", "reject"), starts lowercase unless it begins with an acronym or identifier (`HTTP/2`, `gracefulStopTimeout`), no trailing period. Whole title at most 72 characters (the prefix uses part of the usual 50).

## Choosing the type

| Change | Type |
|---|---|
| New behaviour, API or option | `feat` |
| Bug fix, including bringing code in line with the Spec; a CVE dependency bump | `fix` |
| Spec, README, doc comments only | `docs` |
| Tests only | `test` |
| Restructure with no behaviour change | `refactor` |
| Performance | `perf` |
| Gradle, dependencies, version bumps | `build` (scope `deps` for dependencies) |
| Workflows | `ci` |
| Anything else | `chore` |

When a change fits two types, use the one the user would look for in release notes (`feat` or `fix` over `docs` or `test`).

## Examples

- `fix(listener): reject ports outside 0-65535`
- `feat(client)!: remove deprecated retry configuration`
- `docs(spec): specify retry wait time computation`
- `build(deps): bump netty to 4.1.118`

## Commit messages

Commit subjects follow the same format. Body: blank line after the subject, wrapped at 72, explaining what and why. The repo's CONTRIBUTING asks for subjects of at most 50 characters; stay as close as the prefix allows, never beyond 72. Link issues in the PR description, not the title.
