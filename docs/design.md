# Design: Ballerina Library Skills

Skills for developers of Ballerina libraries. Vocabulary is in [GLOSSARY.md](../GLOSSARY.md); decisions are in [docs/adr](./adr). Research reports (official skills, Tharmigan's skills, library types, spec and PR norms) came from the planning session.

## Principles

- Agent-neutral core, agent overlays in `agents/<agent>.md` per skill (ADR 0004).
- Lean SKILL.md (under about 150 lines); per-type and per-topic detail in `references/`, loaded on demand.
- Deterministic work in pure-Python scripts, tested.
- Nothing is pushed, filed or posted without an explicit user yes.
- Agents work in a separate git worktree by default (a sibling `<repo>.worktrees/<slug>` directory), never in the user's checkout, unless the user asks otherwise.
- Plugin manifest with a version bump on every change, matching `ballerina-libdev`. Destined for a public ballerina-platform repository, then a PR to `ballerina-library/agent-skills`.
- Generated connectors are excluded from spec work; their spec is the OpenAPI definition.

## Skills

### 1. developing-ballerina-libraries
Daily-driver knowledge for working on a Library.
- Detect Implementation type from layout (Pure, Native, Compiler plugin, Tool) and report which Gradle submodules matter.
- Build and test with the Gradle wrapper (`./gradlew clean build`, `-x test`, `-Pgroups`, `-PbalGraalVMTest`, local-dependency recipes). `bal build`/`bal test` only for single tests and diagnosis. The Gradle build must pass locally before pushing.
- Change workflow: code, tests, examples, docs, `changelog.md`; never edit generated files (`Ballerina.toml` comes from `build-config/resources`).
- A Spec change requires the Spec update plus rule tests (happy path and negative) for the changed behaviour.
- Comment practice: self-explanatory code, simplify before commenting, comments only for why, doc comments on every public symbol (Ballerina and Java).
- Test guidance, including the conformance convention (organise by Spec section, `// spec:` comments) in `references/spec-rule-tests.md`.
- Troubleshooting. Per-type references: pure, native, compiler-plugin, tool.

### 2. authoring-library-specs
Tharmigan's `bal-lib-spec-author`, improved and made self-contained: it fetches the merged guide (`ballerina-library/docs/library-specification-guide.md`) and the merged HTTP spec, keeps working files in `.spec-author/`, defines **rule IDs** (`<section>/r<n>`, `<section>/<field>`, `<section>/<diagnostic>`, `<section>/s<n>`) used by gap analysis and `// spec:` test comments, writes a rule-test plan, adds a provisional mapping for Tools (the guide has no tool template), and marks security findings as non-public. Adds a section on writing rule tests. His verify skill's claim checking is reused by skill 3; his spec-review and pipeline skills are deferred.

### 3. analyzing-spec-gaps
Runs after the Spec is written with skill 2. Two modes.

**Repo mode**: whole Library vs whole Spec.
1. Preconditions: a `docs/spec/spec.md` in authoring-skill format. No Spec (Tools): stop and offer skill 2. Stale or non-conforming Spec: warn, offer rewrite first, allow override. Generated connectors: not applicable.
2. Extract Spec rules (numbered rules; sentence-level MUST/SHOULD/MAY fallback) and group into areas.
3. Decide on subagents: recommend them above about 800 spec lines or more than 6 areas; ask the user, default accept. One analysis subagent per area, then separate verification subagents.
4. Trace each rule through public API, native Java, compiler-plugin diagnostics (both directions), positive and negative tests, docs and examples, and examples in the Spec.
5. Classify: code bug, Spec-text problem (incorrect, missing, ambiguous), untested rule (no rule tests) or partially tested rule (for example happy path only). Severity High / Medium / Low (Low items roll into a per-section "minor gaps" checklist).
6. Mandatory verification of every bug: reproduce with a small Ballerina program or existing test, else confirm by reading code. Unverified items are marked and not filed unless the user says so.
7. Security findings are separated and never filed (ADR 0002).
8. Write the Gap report locally (below).

**PR mode**: scoped to the Spec rules a PR touches; output is a "Spec impact" note, never issues.
- Spec change without a Spec update in the PR: flag.
- Behaviour change without Spec update: check whether it fixes a Spec gap; if so no Spec update needed.
- Behaviour change that contradicts the Spec: flag and propose the author sends a BEP first.
- Spec change without rule tests for that behaviour: flag.
- All findings go to PR comments via skill 6.

**Gap report**: `.spec-gap/<yyyy-mm-dd>/report.md`, excluded via `.git/info/exclude`. Overview; Summary table with scores (overall Conformance coverage, target 80%; MUST coverage, target 100%; both shown); then one section per area listing its gaps. Each drafted issue is a file beside it.

The issue-draft file format (front matter, tiers, kinds, labels, bodies) is the contract with skill 4 and is defined in `skills/analyzing-spec-gaps/references/gap-report.md`.

### 4. filing-spec-gap-issues
Turns an approved Gap report into GitHub issues.
- Tree: Epic in `wso2/product-integrator`; Section issues and Leaf issues in `ballerina-platform/ballerina-library`. Target repos are confirmed first and overridable.
- Per Section issue: individual bug Leaf issues, one aggregated "Spec updates" Leaf, one aggregated "Missing tests" Leaf (untested plain, SHOULD and MAY rules). Every untested rule whose keyword is MUST is its own Leaf. Plain rules count in the MUST coverage group but are filed in aggregate.
- Native sub-issues plus a task list in each parent body so each issue is reachable Epic, Section, Leaf.
- Labels: `module/<name>`, `Type/Bug` for bugs, `Type/Task` for Spec updates and Missing tests, an `Area/*` label the user confirms.
- Dry run by default. Approval is per tier (Epic, then Sections, then Leaves) with per-item exclusion by ID. Security findings are never in the batch.
- Created numbers are written back to the draft files so an interrupted run resumes without duplicates.
- Implemented as `scripts/validate_drafts.py` and `scripts/file_issues.py` (dry run by default, `--yes` to write, one tier per run, `--exclude` by id). Labels follow the HTTP campaign (`Type/Epic`, `Area/Ballerina` on the epic; `module/<name>`, `Type/*`, `Priority/*` below) and must already exist; the skill never creates labels.

### 5. submitting-library-prs
- Conventional Commit titles `type(scope): subject` (types: feat, fix, docs, test, refactor, perf, build, ci, chore; `!` for breaking; lowercase imperative subject, no trailing period, at most 72 characters). Overriding warns once and asks for confirmation, not a reason (ADR 0003).
- Honour the repo's PR template. Tick applicable items that are done; mark non-applicable items as `- [ ] ~~Item~~ N/A: reason` (see ballerina-platform/module-ballerina-graphql#1841); leave applicable-but-undone items unticked and tell the user.
- `Fixes: ballerina-platform/ballerina-library#N`, `changelog.md` entry, Gradle build passing, base branch `master` or `main`.
- Backports: offered after bug and vulnerability fixes, done only on the user's yes. The branch strategy is per repo: a support branch per package minor version (preferred, e.g. HTTP) or `2201.<x>.x` per distribution (older, still valid); cherry-pick with a patch-version bump.
- Prepares everything locally; push and PR creation need an explicit yes.

### 6. reviewing-library-prs
- Per-type review checklists from observed maintainer themes: behaviour changes and changelog, Spec and doc drift, tests (regressions must fail on the base branch), Java concurrency and lifecycle, config validation, cross-platform, GraalVM and OpenAPI impact, dependency and CVE bumps, compiler-plugin diagnostic stability. Includes PR-mode gap analysis.
- Comment placement: inline wherever a comment can pin to a line (default); everything else in a single summary comment per review round.
- Implemented with `scripts/build_review.py`, which validates anchors against the diff, builds the review payload, and refuses to approve. Checklists live in `references/checklists/{common,native,compiler-plugin,protocol,tool,connector}.md`.
- Submitted as one GitHub review (inline comments plus summary body). The skill asks the user to pick Comment or Request changes; the default is Request changes when there are Spec violations or functional issues, otherwise Comment. It never approves. The full draft is shown before posting.

## Packaging and quality

- Plugin manifest and version bump on every change.
- Agent overlays: `agents/claude.md` (Claude-specific variables, subagents, question tool) per skill, additive only; other agents add their own file.
- Trigger evals for every skill; behavioural evals for analyzing-spec-gaps, filing-spec-gap-issues and reviewing-library-prs.
- Pure-Python helper scripts, with tests.

## Out of scope for v1

Releases (single and multi-module), regenerating connectors for new API versions, the Integration Store readiness checklist, Tharmigan's spec-review and pipeline skills, peer-library and standards comparison.

## Build order

1. developing-ballerina-libraries
2. authoring-library-specs
3. analyzing-spec-gaps
4. filing-spec-gap-issues
5. submitting-library-prs
6. reviewing-library-prs

Validation on real repos (for example another library, as with the HTTP epic wso2/product-integrator#2941) is parked until you say go.
