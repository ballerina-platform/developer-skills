---
name: authoring-library-specs
description: Use to write or rewrite a Ballerina library specification (docs/spec/spec.md) from the implementation so it follows the library specification guide. Use when a library or tool has no spec, when its spec is outdated or written as a feature guide, or when asked to derive a spec from code. Produces the spec format that analyzing-spec-gaps expects. Not for generated connectors (their spec is the OpenAPI definition).
---

# Authoring a library specification

The implementation is the evidence; the Spec is the contract derived from it. Every rule is traced to the code behind it and verified by running it where possible. Deriving rules this way surfaces **findings** (bugs, undecided behaviour). Findings go to the developer, never into the contract as promises.


**Paths.** `<skill-dir>` is the directory containing this SKILL.md. `scripts/...` and `references/...` are relative to it; every other path (`docs/spec/spec.md`, `.spec-gap/`, ...) is relative to the library repository root. Run scripts from the repository root as `python3 <skill-dir>/scripts/<name>.py`.

**Worktree.** Work in a separate git worktree by default, never in the user's own checkout; see [worktrees.md](references/worktrees.md).

## Stop conditions

- Generated connector (spec is `docs/spec/openapi.json`): not applicable. Stop.
- You cannot build or run the library at all: say so; continue read-only and mark every claim `read`.

## References (read when a step says so)

- [spec-guide.md](references/spec-guide.md): fetch the authoritative guide, the reference spec, rule IDs. **The guide wins over this skill.**
- [library-kinds.md](references/library-kinds.md): what to inventory per implementation type, including tools.
- [findings.md](references/findings.md): finding kinds, evidence, how each is treated in the Spec, reports.
- [verification.md](references/verification.md): verify a claim by running it.
- [rule-ids-and-tests.md](references/rule-ids-and-tests.md): rule IDs and the rule-test plan.

## Modes

- **New**: no Spec or only a stub.
- **Rewrite**: a Spec exists. Write a new one from the implementation and account for every statement of the old one (kept, corrected, moved, dropped).

Work **interactively** with a developer present, stopping at the two checkpoints. In **report mode** (subagent, or told not to stop) skip them and return the report in `findings.md`.

Working files live in `.spec-author/` at the repo root (add it to `.git/info/exclude`): `inventory.md`, `trace.md`, `findings.md`, `decisions.md`, `old-claims.md` (rewrite). On resume, read `findings.md` and `decisions.md` first and never re-ask a recorded question. Resume only when the recorded commit matches.

## Steps

### 1. Prepare
Read `spec-guide.md` and fetch the guide it points to, then `findings.md`, `verification.md`, and the section of `library-kinds.md` for this library's type (run the developing-ballerina-libraries `detect_type.py` if available, otherwise inspect the layout). Decide the mode from `docs/spec/spec.md`. Record library, version, commit and mode in `inventory.md`.

### 2. Inventory the library
Build `inventory.md`: a map from the public surface to feature sections, using the sources listed for the library's type. Record each absent source explicitly ("no compiler plugin", "no configurables") so an empty section reads as checked. Group the surface into features in the order a user meets them. In rewrite mode, extract every normative statement of the old Spec into `old-claims.md`.

Done when every public symbol, configurable and diagnostic code is assigned to a feature or listed as excluded with a reason. Deprecated symbols still belong to a feature, marked deprecated.

**Checkpoint 1 (interactive):** show the feature outline, one line per feature; ask the developer to confirm or reshape it.

### 3. Derive and verify the rules
For each feature fill the guide's feature template from the code, following each entry point through Ballerina, native and platform layers. Configuration defaults exactly as the code sets them, special values found where they are consumed (not declared). Behaviour as numbered rules covering success, each failure, boundaries and observable ordering. Errors with concrete types. Interactions. Compile-time validation with diagnostic codes.

Verify as you derive (see `verification.md`). When a run contradicts the code reading, the run wins.

Record each rule's **trace** in `trace.md` (rule ID, code locations by function name, `verified` with input and output or `read` with the reason, and existing tests if any). Record findings at once per `findings.md`. In rewrite mode mark each old claim.

**Parallelise when large.** Estimate the size: more than about ten feature sections or an old Spec over about 800 lines. If your agent can run subagents, recommend one subagent per feature group and ask the user to accept or reject (default: accept). Give each subagent the references, its slice of the inventory, a distinct port range and the expected output (section draft, trace, findings). Merge, renumber findings into one sequence, and check cross-section interactions yourself. Otherwise continue in one context.

Done when every inventory item has a configuration row or a rule, every rule has a trace, every bug is verified or states why not, and every old claim is marked.

### 4. Present findings
Check findings against existing issues (`findings.md`). **Checkpoint 2 (interactive):** show a table of findings (number, kind, statement, evidence level, known issue); ask the questions grouped by feature; record every answer in `decisions.md` and apply it. In report mode apply the policy table's defaults and record them.

### 5. Write the Spec
Write `docs/spec/spec.md` following the guide. In addition: treat each finding per the policy table; add examples where rules are hard to follow alone; write the contents exactly as the guide says; mark deprecated features; collect security-relevant behaviour that is already documented and safe to publish in the security considerations section (never the risk behind an unfixed security finding; ask the user first); fill _Owners_ from `CODEOWNERS`, set dates to today, leave _Reviewers_ blank and flag it; keep version history out (it lives in the changelog). In rewrite mode move removed content to its new home in the same change.

### 6. Check the document
Compile every example (Spec, README, API docs) and assert stated outcomes (`verification.md`); resolve every internal link; check fence balance and that the contents list exactly the right headings; apply the guide's reviewer checklist. Write the rule-test plan (`rule-ids-and-tests.md`).

### 7. Hand over
Give the report in `findings.md`: Spec path and counts, findings by kind (verified first), open questions, corrected old statements (for the PR description), rules that state intended behaviour the release lacks, coverage, fields left for owners, the rule-test plan summary and a proposed changelog entry.

Do not commit, push, file issues or edit the changelog unless asked. **Security findings are never filed publicly**; list them to the user, marked as non-public.
