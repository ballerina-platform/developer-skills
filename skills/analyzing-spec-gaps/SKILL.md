---
name: analyzing-spec-gaps
description: Use to find gaps between a Ballerina library's specification (docs/spec/spec.md) and its implementation, tests and docs, either for a whole library (Repo mode) or for a pull request (PR mode). Produces a local Gap report and drafts for GitHub issues; never files them itself. Triggers on "spec gap analysis", "does this library conform to its spec", "does this PR break the spec", "check this change against the spec". Not for generated connectors, and not for libraries without a spec (use authoring-library-specs first).
---

# Analyzing spec gaps

A **Spec gap** is any difference between the Spec and the Library: an implementation bug, a Spec-text problem (incorrect, missing, ambiguous), or a Spec rule that is not confirmed by tests. This skill finds them with evidence. Rule IDs are defined in [rule-ids](references/rule-ids.md).


**Paths.** `<skill-dir>` is the directory containing this SKILL.md. `scripts/...` and `references/...` are relative to it; every other path (`docs/spec/spec.md`, `.spec-gap/`, ...) is relative to the library repository root. Run scripts from the repository root as `python3 <skill-dir>/scripts/<name>.py`.

**Worktree.** Work in a separate git worktree by default, never in the user's own checkout; see [worktrees.md](references/worktrees.md).

## Hard rules

1. **Never file, post or push.** Output is local files. `filing-spec-gap-issues` creates issues; `reviewing-library-prs` posts PR comments.
2. **Security findings are never in issue drafts.** Put them in `security.md`, mark them non-public, and tell the user plainly they must not be made public.
3. **Every bug is verified** (reproduced by a program or test, or confirmed by reading and labelled `read`). Unverified bugs are marked and not drafted as issues unless the user says so.
4. **Every verdict cites evidence** (file and function; test names). No verdict from memory.
5. The Spec is the reference. When the Spec is wrong, say so; do not "fix" the code to match a wrong Spec.

## Preconditions

- Generated connector (spec is OpenAPI): not applicable. Stop.
- No `docs/spec/spec.md` (typical for Tools): stop and offer `authoring-library-specs`. Do not invent a Spec from the code.
- Spec not in the guide's format (the extractor's `format.guide_format` is false, or the Spec is stale, e.g. grpc/websocket): warn, list the reasons, and offer to rewrite first. Continue only if the user says so, and note in the report that rule IDs are approximate.

## Choose the mode

- User asks about a whole library, a release, a spec rewrite → **Repo mode**: [repo-mode.md](references/repo-mode.md).
- User asks about a diff, branch or PR → **PR mode**: [pr-mode.md](references/pr-mode.md).

Both modes share: [rule-ids.md](references/rule-ids.md), [classification.md](references/classification.md) (kinds, severity, verdicts), [tracing.md](references/tracing.md) (where to look per library type) and [verification.md](references/verification.md).

## Outputs

Repo mode writes to `.spec-gap/<yyyy-mm-dd>/` in the Library repo (add `.spec-gap/` to `.git/info/exclude`): `rules.json`, `report.md`, `security.md` (if any), `issues/*.md` drafts. Format: [gap-report.md](references/gap-report.md). PR mode writes `.spec-gap/pr-<n>/spec-impact.md`.

## Report to the user

State: mode, Spec path and rule count, coverage numbers, gaps by kind and severity, security findings (separately, non-public), what was not examined, and the next step (`filing-spec-gap-issues` for Repo mode; fix or comment for PR mode).
