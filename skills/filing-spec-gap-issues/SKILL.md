---
name: filing-spec-gap-issues
description: Use to turn an approved spec Gap report (from analyzing-spec-gaps) into GitHub issues - one epic, section issues, then leaf issues - linked as sub-issues so every issue is reachable epic to section to leaf. Triggers on "file the gap issues", "create the epic and sub-issues from the gap report", "publish the spec gap report to GitHub". Never files security findings.
---

# Filing spec gap issues

Creates the issue tree from the drafts that `analyzing-spec-gaps` wrote to `.spec-gap/<date>/issues/`. This is the only skill that bulk-writes to GitHub, so it is cautious: dry run first, approval per tier, resumable, no duplicates.


**Paths.** `<skill-dir>` is the directory containing this SKILL.md. `scripts/...` and `references/...` are relative to it; every other path (`docs/spec/spec.md`, `.spec-gap/`, ...) is relative to the library repository root. Run scripts from the repository root as `python3 <skill-dir>/scripts/<name>.py`.

## Hard rules

1. **Never file a security finding.** Findings live in `security.md` and are not drafts. If any draft looks like it carries security detail, stop and ask. Remind the user that those findings are non-public and must not be made public.
2. **Dry run is the default.** Create nothing until the user has approved that tier.
3. **Approval per tier, in order:** epic, then section issues, then leaf issues. For each tier the user may exclude or edit items by id. Never move on to the next tier without the previous one filed.
4. **Confirm target repos and labels first.** Defaults: epic in `wso2/product-integrator`, section and leaf issues in `ballerina-platform/ballerina-library`. Both overridable.
5. **Never edit, close, relabel or comment on existing issues.** The only edits are to the parent issues this run created (refreshing their sub-issue list).
6. **Never create labels** without the user's approval. Missing labels stop the run.
7. Do not assign people, set milestones or add to projects unless the user asks.

## Steps

1. **Locate the report.** Use the report directory the user names, or the newest `.spec-gap/<date>/` that has `issues/` in the checkout or worktree where the analysis ran (ask if you cannot find it). Read `report.md` summary to know what is being filed.
2. **Validate.** `python3 <skill-dir>/scripts/validate_drafts.py <report-dir>`. Fix or ask about every problem. A clean result is required.
3. **Check access and conventions.** `gh auth status`; `gh repo view <repo>` for both repos; confirm sub-issues work across repos (see [github-mechanics.md](references/github-mechanics.md)). Show the user the proposed repos and labels (default set: [github-mechanics.md](references/github-mechanics.md)) and get a yes.
4. **Epic.** Dry run, show, get approval, then run with `--yes`:
   ```sh
   python3 <skill-dir>/scripts/file_issues.py <report-dir> --tier epic --epic-repo <e> --repo <r> --epic-labels <labels>
   python3 <skill-dir>/scripts/file_issues.py <report-dir> --tier epic ... --yes
   ```
5. **Section issues.** Same with `--tier section --labels <module/<name> and any other labels the user confirmed>`. Show the list; the user may exclude ids with `--exclude`.
6. **Leaf issues.** Same with `--tier leaf --labels <the same labels> --priority-labels` (adds `Priority/<severity>` to bugs). Show the list grouped by section; the user may exclude ids.
7. **Verify and log.** `gh api repos/<epic-repo>/issues/<epic-number>/sub_issues` and a section's list match the drafts. Write `filing-log.md` in the report directory: every created issue (ref, URL, title), anything excluded or skipped, and any error. Show the user the epic URL.

## Resume and failures

Labels and duplicate titles are checked before anything is created, in dry runs too; any problem stops the tier with nothing created. If a section issue is excluded, its leaves are skipped (reported), not failed. The script records `issue`, `issue_id` and `linked` in each draft as it goes, so re-running a tier skips filed issues and only completes missing links. If it stops (rate limit, network, missing label), fix the cause and re-run the same command. If it reports that an issue with the exact title already exists, ask the user: retitle the draft, or, only when that issue is clearly from an earlier interrupted run of this same report, set `issue:` and `issue_id:` in the draft to adopt it. Never create a duplicate or link another library's issue.

## Report to the user

State what was filed (counts per tier with the epic link), what was excluded or failed, and that security findings were left out and remain for them to handle outside GitHub issues.
