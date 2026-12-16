# Findings and comment style

## findings.json

```json
[{
  "id": "R1",
  "severity": "high | medium | low | nit",
  "category": "spec-gap | functional | tests | docs | design | compat | process | style",
  "title": "short statement of the problem",
  "body": "why it is a problem, evidence, and what to do",
  "path": "ballerina/listener.bal",
  "line": 42,
  "start_line": null,
  "side": "RIGHT",
  "suggestion": null,
  "security": false
}]
```

- `path` and `line` are the location in the diff: `RIGHT` side = the new file, `LEFT` = removed lines. Leave `path` and `line` null for findings that are not tied to one line. A line outside the diff is demoted to the summary by `build_review.py`.
- `security`: true for a finding with security impact. Such findings never go in `findings.json`: `build_review.py` refuses to build if one is present. Keep them out and report them to the user privately.
- `suggestion`: exact replacement text for the line(s), rendered as a GitHub suggestion block. Only when you are certain it is correct and complete; never for multi-file or design changes.
- **Categories.** `spec-gap`: code or tests contradict the Spec, a behaviour change lacks its Spec update or rule tests, or a BEP is needed. `functional`: a defect, regression, race, leak, panic, wrong error. These two default the review to Request changes. `tests`: missing or weak tests. `docs`: doc comments, README, changelog, `@since`. `design`: API shape, duplication, structure. `compat`: breaking change or silent behaviour change not flagged. `process`: PR title, template, linked issue. `style`: formatting and naming.
- **Severity.** `high` blocks merging; `medium` should be fixed in this PR; `low` is worth fixing; `nit` is optional.

## Wording

- Lead with the problem in one sentence, then the evidence (the code path, the rule `5.4.3/r2`, the failing input), then the ask. Maintainers' comments are short and specific.
- One issue per comment. No praise padding, no restating the code.
- State uncertainty honestly: "I could not run this" or "possible race, please confirm". Phrase a hypothesis as a question.
- Refer to Spec rules by ID and quote the rule when it matters.
- Do not paste the PR author's code back unless it is a suggestion block.
- For an out-of-scope observation, ask for a follow-up issue instead of blocking, and say so.
- Never include secrets, tokens or personal data. Never include security details (see SKILL.md rule 4).
