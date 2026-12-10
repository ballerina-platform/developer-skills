---
name: reviewing-library-prs
description: Use to review a pull request in a Ballerina library repository - checks the change against the library's spec (by running analyzing-spec-gaps in PR mode), tests, docs, Java and compiler-plugin concerns, and PR conventions, then drafts one GitHub review with inline comments plus a single summary comment. Triggers on "review this PR", "review PR 1841", "check this change before I merge", "re-review after the fixes". Drafts locally and asks before posting.
---

# Reviewing library PRs

Review a PR the way Ballerina library maintainers do, and prepare one GitHub review. Findings come from evidence in the diff, the code, the Spec and CI, not from impressions.


**Paths.** `<skill-dir>` is the directory containing this SKILL.md. `scripts/...` and `references/...` are relative to it; every other path (`docs/spec/spec.md`, `.spec-gap/`, ...) is relative to the library repository root. Run scripts from the repository root as `python3 <skill-dir>/scripts/<name>.py`.

**Worktree.** Work in a separate git worktree by default, never in the user's own checkout; see [worktrees.md](references/worktrees.md).

## Hard rules

1. **Never approve.** Approving is the human's call. The review event is `COMMENT` or `REQUEST_CHANGES`, chosen by the user.
2. **Never post without the user's yes** after they have seen the full draft (every comment, the event, the target PR).
3. **Do not change the user's working tree.** Fetch the PR through `gh` (`gh pr view`, `gh pr diff`, `gh api`) and review the code in a worktree at the PR head, which is also where you build or run reproducers.
4. **A finding with security impact is never posted in public.** Show it to the user separately, marked non-public, and leave the decision on how to raise it to them. Do not put it in the draft review.
5. Do not repeat comments that already exist on the PR (maintainers', CodeRabbit's, earlier rounds). Read them first.
6. Only comment on what you verified or can point to. Mark a hypothesis as a question, not a defect.

## Steps

1. **Gather.** PR metadata, base and head, changed files, CI checks, linked issue, existing reviews and threads. Then create a detached worktree at the PR head (worktrees.md) and do all reading, tracing, `detect_type.py` and PR-mode work there, so you review the PR's code and Spec, not whatever the user has checked out. The diff and metadata:
   ```sh
   gh pr view <n> --json title,body,baseRefName,headRefName,headRefOid,files,statusCheckRollup,reviews,comments,closingIssuesReferences
   gh pr diff <n> > .pr-review/pr-<n>/change.diff
   gh api repos/<owner>/<repo>/pulls/<n>/comments --paginate
   ```
   Write working files to `.pr-review/pr-<n>/` (add `.pr-review/` to `.git/info/exclude`).
2. **Classify the library** (implementation type and category) with `developing-ballerina-libraries` `detect_type.py` if available, and read the checklists that apply: [common](references/checklists/common.md) always, plus [native](references/checklists/native.md), [compiler-plugin](references/checklists/compiler-plugin.md), [protocol](references/checklists/protocol.md), [tool](references/checklists/tool.md), [connector](references/checklists/connector.md).
3. **Spec impact.** If the library has a Spec, run `analyzing-spec-gaps` in PR mode on the diff. Its Findings (missing Spec update, missing rule tests, contradicts the Spec, introduces a bug, needs a BEP) become review findings with category `spec-gap`. Its `Non-public (security)` section never becomes a review finding; report it to the user separately.
4. **Review the change** against the checklists. Also check: the PR title is a Conventional Commit and the description follows the template; checklist ticks are true and N/A items have valid reasons; CI results (a red check is a finding unless unrelated and explained). When a bug fix claims a regression test, check that it fails without the fix (worktree run, where feasible).
5. **Write findings** to `.pr-review/pr-<n>/findings.json` ([comment-style.md](references/comment-style.md) for the schema and wording). Anchor each finding to a file and line in the diff whenever it can be pinned to one.
6. **Build the review.**
   ```sh
   python3 <skill-dir>/scripts/build_review.py .pr-review/pr-<n>/change.diff .pr-review/pr-<n>/findings.json --commit <headRefOid> --round <n> > .pr-review/pr-<n>/review.json
   ```
   It validates anchors against the diff, puts anchored findings inline, puts everything else into one summary comment, and reports the default event.
7. **Show the draft**: a table of findings (id, severity, category, location), the inline comments, the summary comment, the security findings (separately), and the event. Then ask the user to pick **Comment** or **Request changes**. Default: **Request changes** when any finding is a Spec violation or a functional issue; otherwise **Comment**. If there are no findings, say so and post nothing; approval is theirs.
8. **Post** on a yes, with the chosen event (`--event` to rebuild if it differs from the default):
   ```sh
   gh api repos/<owner>/<repo>/pulls/<n>/reviews --method POST --input .pr-review/pr-<n>/review.json
   ```
   Print the review URL.

## Comment placement

- **Inline is the default.** If a comment can be pinned to a line in the diff, it goes inline.
- **One summary comment per review round** carries everything that cannot be pinned to a line (missing tests, missing Spec update, description or changelog problems, design concerns, CI failures). Do not post several general comments in one round.

## Later rounds

When the author has pushed fixes, re-read the earlier threads, check whether each is addressed (in the new diff), and build the next round (`--round`) with only new findings plus a one-line status of the earlier ones in the overview. Do not re-raise addressed points.

## Report to the user

State: PR, head commit reviewed, findings by severity and category, what you ran (and what you could not), security findings (non-public), the event chosen, and whether the review was posted.
