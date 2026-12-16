---
name: submitting-library-prs
description: Use to prepare and submit a pull request for a change in a Ballerina library repository - branch, commits, Conventional Commit title, changelog, PR body from the repo's template with the checklist filled in, and backport PRs. Triggers on "submit a PR", "open a pull request", "prepare this change for review", "backport this to 2201.x.x", "write the PR description". Prepares everything locally and asks before pushing or opening the PR.
---

# Submitting library PRs

Take a finished change to a reviewable PR that follows the Ballerina library conventions, and fill the PR template honestly.


**Paths.** `<skill-dir>` is the directory containing this SKILL.md. `scripts/...` and `references/...` are relative to it; every other path (`docs/spec/spec.md`, `.spec-gap/`, ...) is relative to the library repository root. Run scripts from the repository root as `python3 <skill-dir>/scripts/<name>.py`.

**Worktree.** Work in a separate git worktree by default, never in the user's own checkout; see [worktrees.md](references/worktrees.md).

## Hard rules

1. **Never push, create the PR, or request reviewers without an explicit yes from the user in this session.** Prepare locally first and show the result.
2. **`./gradlew clean build` must have passed locally on the final commit** (use `developing-ballerina-libraries`). If it has not been run or cannot be run, say so in the PR body and to the user; never claim it passed.
3. **PR titles and commit subjects are Conventional Commits**, because libraries squash and merge and the squash commit takes the PR title. See [conventional-commits.md](references/conventional-commits.md). If the user asks to change that format, warn once (below), then follow their choice.
4. **Honour the repo's PR template**; do not replace it. Tick what is true; strike through what does not apply, with a reason. See [pr-body.md](references/pr-body.md).
5. Never commit secrets, local-dependency changes (local `version` or repository overrides), or hand-edits to generated TOML files. Never force-push or rewrite history that is already pushed unless the user asks.
6. A security fix is a special case: do not describe the vulnerability anywhere public: PR title and body, commit messages, branch name, changelog entry, Spec text, test names and fixtures, code comments, or the `Fixes:` issue link. Ask the user how to word each of these (neutral wording such as "harden input validation") and whether the fix should go through the project's private security process instead of a public PR.

## Steps

1. **Inspect.** `git status`, current branch, default branch (`master` or `main`: `git symbolic-ref refs/remotes/origin/HEAD`), remotes (contributors work from forks), commits ahead of base. Refuse to prepare a PR from the default branch; offer to create a branch in a worktree (any short slug; the repo has no branch convention).
2. **Pre-flight.** Work through [preflight.md](references/preflight.md): linked issue, build, tests, changelog, Spec impact, native image, generated files.
3. **Commits.** Make sure commit subjects follow the format and that each commit is a coherent step. Do not squash or rewrite unless asked; the squash-merge uses the PR title anyway.
4. **Title.** Propose it yourself; do not ask the user to write it. Derive it from the diff, the commits and the linked issue: choose the type from what the change does ([conventional-commits.md](references/conventional-commits.md)), the scope from the area touched, and a subject that states the outcome in imperative mood. Validate it with `python3 <skill-dir>/scripts/check_title.py "<title>"`. Show the proposal with a one-line reason for the type (for example "fix: it brings the listener in line with spec rule 3.2/r4"). The user may reword it freely in the conventional format; only a change away from the format triggers the warning below.
5. **Body.** Build it from the repo's template ([pr-body.md](references/pr-body.md)); fill the checklist with `scripts/checklist.py`.
6. **Show the draft** (title, body, base branch, head, the commits) and write it to `.pr-draft/` (add `.pr-draft/` to `.git/info/exclude`). Report every checklist item still open and why.
7. **Ask**, then on a yes: push the branch to the user's fork or remote, and `gh pr create --base <base> --head <head> --title ... --body-file ...`. Add `--draft` only if the user asked for a draft PR. Print the PR URL.

## Overriding the title format

Rewording the proposed title within the conventional format needs no warning. If the user asks for a non-conventional title or commit style, warn once and ask whether they are sure: "The libraries squash and merge, so this PR title becomes the commit message on the default branch. The conventional format is used so history is consistent and release notes can be derived. Overriding needs a good reason. Do you want to override it?" You do not need the reason. If they confirm, use their format and move on.

## Backports

Offer a backport whenever the change is a bug fix or a vulnerability fix (type `fix`, or a CVE bump): after the PR is prepared, ask the user whether it needs to be backported and to which branches. Do not backport unless they say yes; for feature work, only when they ask. See [backport.md](references/backport.md). Backport branches follow the repo's strategy, which varies (support branch per minor version, or per distribution).

## Report to the user

State: branch, title, base, checklist state (done, N/A with reasons, open), build result, whether the PR was created, and anything you could not verify.
