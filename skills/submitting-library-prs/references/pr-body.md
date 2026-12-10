# PR body

## Template

Use the repo's template under `.github/`: `.github/pull_request_template.md` (or `PULL_REQUEST_TEMPLATE.md`, or a `.github/PULL_REQUEST_TEMPLATE/` folder: ask which). `detect_type.py` reports it as `pr_template`. Ignore templates at the repository root: some older packages still have them, but only `.github/` is current. Issue templates are irrelevant: issues are disabled on library repositories and tracked in `ballerina-platform/ballerina-library`. Keep its headings and order. The stdlib template is `Purpose`, `Examples`, `Checklist` (Linked to an issue; Updated the changelog; Added tests; Updated the spec; Checked native-image compatibility; plus repo-specific items). Tools and connector repos use longer WSO2-style templates; fill every section that has a place for content.

If the repo has no template, use `Purpose`, `Examples`, `Checklist` with the five standard items.

## Filling it

- **Purpose**: why the change is needed, then what it does, in prose. Include `Fixes: ballerina-platform/ballerina-library#N` (or `Related to:` for partial work).
- **Examples**: a short before/after or a snippet showing the behaviour. For a pure refactor or CI change write "N/A" with a reason.
- **Extra sections** only when they carry information: `Behaviour change` (list every observable change; required for anything under `Changed` in the changelog), `Spec ambiguity` (rules found unclear), `Skipped / not done`, `Known limitations`, `Follow-up issues` (link them). Include `BREAKING CHANGE` details for a breaking change.
- **Build and tests**: say what was run (`./gradlew clean build` result), and what was not.
- Security fixes: see SKILL.md rule 6.

## Checklist rules

For each item decide one of:

| State | Meaning | Rendered |
|---|---|---|
| done | applies and is true | `- [x] item` |
| N/A | does not apply to this change | `- [ ] ~~item~~ N/A: <reason>` (an unticked box with struck-through text, as in graphql PR #1841) |
| open | applies but is not done | `- [ ] item` unchanged, and told to the user |

Marking every item is not mandatory, but try to resolve every relevant one. Never tick an item you did not verify. The reason after `N/A:` is required and should be specific ("no native changes", "behaviour unchanged, test-only").

```sh
python3 <skill-dir>/scripts/checklist.py <template> --list      # see the items
python3 <skill-dir>/scripts/checklist.py <template> .pr-draft/decisions.json > .pr-draft/body.md
```
`decisions.json`: `[{"match": "changelog", "state": "done"}, {"match": "spec", "state": "na", "reason": "no behaviour change"}]`. The report on stderr lists open items and decisions that matched nothing; fix those before showing the draft.
