# Gap report

All files under `.spec-gap/<yyyy-mm-dd>/` in the Library repo (excluded from git via `.git/info/exclude`).

## report.md

```markdown
# Spec gap report: <library> <version>, commit <sha>

## Overview
<Spec path and last-updated date, mode, how it was run (subagents or not), what was and was not examined, whether rule IDs are exact or approximate.>

## Summary
| Area | Spec sections | Rules | Conforming | Bugs H/M/L | Spec updates | Untested MUST | Untested SHOULD/MAY | Coverage | MUST coverage |
|---|---|---|---|---|---|---|---|---|---|
| ... |
| **Total** | | | | | | | | **X%** (target 80%) | **Y%** (target 100%) |

Score: conforming rules <conforming> of <checked> checked, coverage X%, MUST coverage Y% (`coverage.py` prints all three).
Security findings: <count> (listed separately, non-public; **this count and the findings never go into the epic body, section bodies or any draft**).

## <Area 1: title>  (Spec §<sections>)
### Bugs
- G3 (High) <statement>: rule <id>; evidence <...>; verification <confirmed>; known: <issue or none>
### Spec updates
- G7 <incorrect|missing|ambiguous> §<section>: <text>
### Untested MUST rules
- <id>: <rule, short>
### Missing tests (SHOULD/MAY)
- <id> ...
### Minor gaps (Low)
- ...

## Appendix: refuted and unverifiable candidates
## Appendix: rules not checkable
```

Compute the numbers with `python3 <skill-dir>/scripts/coverage.py rules.json`. Coverage is confirmed / checkable rules; MUST group is `must` plus `plain`.

## security.md

Only if security findings exist. Each entry: rule ID, description, evidence, reproduction, suggested severity, and the line `NON-PUBLIC: do not file as a public issue or comment.`

## Issue drafts: `issues/*.md`

The contract with `filing-spec-gap-issues`. One file per issue, YAML front matter then the Markdown body.

```markdown
---
id: leaf-04-03            # unique local id
tier: epic | section | leaf
parent: section-04        # leaf -> section id; section -> epic; epic has none
kind: epic | section | bug | spec-updates | missing-tests | minor-gaps | untested-must
severity: high | medium | low | none
title: <issue title>
labels: [Type/Bug]
rule_ids: [5.4.3/r2]
known: []                 # existing issue links, if any
issue: null               # set by the filing skill to <owner>/<repo>#<number>
issue_id: null            # set by the filing skill: GitHub's numeric issue id
linked: false             # set by the filing skill once linked as a sub-issue
---
<body>
```

Body placeholders replaced when the issue is created: `{{parent_url}}` and `{{parent_ref}}` (the parent's URL and `owner/repo#N`). Epic and section bodies contain a block `<!-- sub-issues -->` ... `<!-- /sub-issues -->`; the filing skill regenerates the task list of children between the markers once they exist (leave it empty in the draft).

Files: `issues/epic.md`, `issues/section-<area>.md`, `issues/leaf-<area>-<n>.md`. Per area: one section issue; one leaf per High/Medium bug; one `minor-gaps` leaf if there are Low bugs; one `spec-updates` leaf if there are spec-text gaps; one `missing-tests` leaf if there are untested plain, SHOULD or MAY rules; one `untested-must` leaf per untested rule whose keyword is MUST. Titles must be unique across all drafts (the validator checks), and an area may have at most 100 leaves. Labels in drafts: `Type/Bug` for bugs, `Type/Task` for the others, `Type/Epic` for the epic. The filing skill adds the repo-wide labels (following the HTTP campaign: `module/<name>`, `Priority/<High|Medium|Low>` on bugs, `Area/*` on the epic), confirmed by the user and checked to exist.

Section and leaf titles carry no package prefix; labels (`module/<name>`, `Area/*`) identify the package and area. The epic lives in a shared repository, so its title does carry one: `[Ballerina][<library name>] Spec conformance gaps (<date>)`, for example `[Ballerina][HTTP] Spec conformance gaps (2026-12-02)`. Epic: see that title; section: `Spec alignment: <area title>`; aggregate leaves: `Spec updates: <area title>`, `Missing tests: <area title>`, `Minor gaps: <area title>`; individual leaves state the behaviour, not the fix, e.g. `Listener ignores http1Settings unless httpVersion is HTTP_1_1`.

Bodies:
- **epic**: overview, the summary table, the list of sections (task list to be completed by the filing skill), how the gaps were found, coverage numbers.
- **section**: Spec sections covered, counts, task list of its leaves (placeholders replaced with issue numbers on filing).
- **bug**: Summary; Spec rule(s) (id and quoted text); Expected; Actual; Reproducer (code); Evidence; Impact; Suggested fix direction (optional).
- **spec-updates**: checklist, one item per problem: `- [ ] §<section> <incorrect|missing|ambiguous>: <what to change>`.
- **missing-tests**: table of rule ID, rule summary, missing happy-path / negative.
- **minor-gaps**: checklist of low bugs, each with rule ID and one-line evidence.
- **untested-must**: the rule, what tests exist, which are missing, suggested test cases.

No draft may contain a security finding or its details.
