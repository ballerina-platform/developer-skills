# Findings

A **finding** is anything the developer must know or decide: the code does something it should not, nobody decided a behaviour, or the Spec and code disagree. Record them as you work, present them at checkpoints, and never file them yourself.

## Kinds

| Kind | Meaning |
|---|---|
| **bug** | Implementation contradicts intended behaviour: clearly wrong, violates a MUST of a standard it implements, contradicts its API docs or tests, or is inconsistent with a sibling feature. |
| **question** | Plausible, but nobody visibly decided it and a reasonable user could expect otherwise. |
| **improvement** | Intended and correct, but something users expect or a standard recommends (SHOULD) is missing. |
| **doc** | The Spec, API docs, README or examples are wrong or incomplete; the implementation is right. |

When unsure between bug and question, choose question.

Mapping to `analyzing-spec-gaps` gap kinds: **bug** = `bug`; **doc** = `spec-text`; **question** and **improvement** have no gap kind until answered (an answered "wrong" becomes a bug). Authoring findings are not Gap report input; gap analysis re-derives its own.

## Evidence

State how each finding was established: **verified** (ran code, with exact input and output), **read** (code reading only; a hypothesis; give function names, not bare line numbers), **verified symptom, read cause**, or **spec** (from Spec text alone). Verify every bug and every finding about runtime behaviour when the toolchain allows.

## Security

A finding with security impact (authentication, authorization, TLS, resource limits, input validation, canonicalisation) is a **security finding**. Mark it so. It is never put in a public issue, comment, PR or **the Spec**: the Spec is committed in a public PR and published. List it to the user separately as non-public and let them decide how to handle it. In the Spec, mark the behaviour _unspecified_ with **no risk description**. Do not add text about the risk or the avoiding configuration to the security considerations section until the user agrees (default: not until the fix is released). Keep the risk text only in the non-public report.

## Existing issues

Before presenting, check each finding against existing issues (read-only):

```sh
gh issue list --repo ballerina-platform/ballerina-library --label module/<name> --state all --limit 500 --json number,title,state
gh search issues '<terms>' --repo ballerina-platform/ballerina-library --json number,title,state,url
```
List the module's issues first, then search two or three term sets per finding without the module name. Mark already-reported findings with the link.

## Record format

```markdown
### F<n>. <statement of the behaviour, not of the fix>
- Kind: bug | question | improvement | doc
- Security: yes | no
- Area: <Spec section>
- Rule ID: <id from rule-ids-and-tests.md, or none>
- Evidence: verified | read | verified symptom, read cause | spec — <locations, observed vs expected>
- Reproducer: <scratch package path or snippet>, or none
- Known: <issue link>, or none
- Impact: <who and how>
- Options: <for questions: 2-3 choices, recommended first>
- Spec handling: <per the table below>
```

## How the Spec treats a finding

The Spec states what users may rely on. Never state a known bug as specified behaviour.

| Finding | Spec text |
|---|---|
| bug, intended behaviour determined by API docs, tests, a standard or a sibling feature | the **intended** behaviour; bug listed for the developer |
| bug, fix is a design choice | the property every plausible fix shares (e.g. "returns an `Error`"); the rest _unspecified_; ask as a question. A panic or hang is never specified behaviour |
| question, unanswered | the **current** behaviour |
| question with security impact, unanswered | _unspecified_, no risk text (see Security) |
| question about a non-contractual detail (e.g. message text) | _unspecified_ or _implementation-defined_ |
| question answered "intended" | current behaviour stays |
| question answered "wrong" | becomes a bug; text states intended behaviour |
| question answered "improve later" | current behaviour stays; improvement |
| improvement | current behaviour only |
| doc | Spec follows the implementation; wrong text listed |

When the Spec states intended behaviour the release lacks, cite the finding in the trace and list it in the report so nobody mistakes the gap for a Spec error.

## Interactive mode

Present findings at checkpoints, not one by one. Lead with a table (number, kind, statement, evidence, known issue). Ask questions in groups by feature, at most four at a time, each naming the behaviour, the current result and the options with the recommended first. Bugs are shown, not asked; the developer may contest them. Record every answer in `decisions.md` as `F<n>: <decision> — <their words>`.

## Report mode

Do not stop for answers. Apply the policy table with questions unanswered, record each default in `decisions.md` as `F<n>: default — <row>`, and return:

```markdown
# Spec authoring report: <library> <version, commit>
## Summary
## Specification   (path; counts of sections, numbered rules, table rows, examples, _unspecified_ markers; for a rewrite, corrected old statements)
## Questions for the developer
## Bugs            (verified first)
## Security findings (non-public)
## Improvements
## Doc corrections
## Rule-test plan summary
## Coverage        (what was examined and run, and what was not; a run is a sample)
## Proposed changelog entry
## Files
```
Omit sections that do not apply.
