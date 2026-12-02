# Working in git worktrees

**Default: do all work on a library repository in a separate git worktree, never in the user's own checkout.** This keeps the user's working tree and branch untouched, lets several agents work in parallel, and gives each task a clean build. Use the user's checkout only if they explicitly ask for it.

## Create

Find the default branch (`git symbolic-ref refs/remotes/origin/HEAD`, usually `master` or `main`) and `git fetch origin` first.

| Purpose | Command |
|---|---|
| New change (branch from the default branch, or from a support branch for a backport) | `git worktree add -b <branch> <dir> origin/<base>` |
| Continue an existing branch | `git worktree add <dir> <branch>` (fails if it is checked out elsewhere: ask the user) |
| Read-only analysis or review at a commit | `git worktree add --detach <dir> <commit>` |
| A pull request's head | `git fetch origin pull/<n>/head && git worktree add --detach <dir> FETCH_HEAD` |

**Location:** a sibling of the user's checkout, `<parent>/<repo>.worktrees/<slug>`, where `<slug>` comes from the branch or purpose. Never create a worktree inside the repository.

## Work in it

- Run builds, tests, scripts and all file edits inside the worktree. Credentials are environment variables (`packageUser`, `packagePAT`) and are unaffected; the first Gradle build in a new worktree downloads dependencies again, so say so.
- Working directories (`.spec-gap/`, `.spec-author/`, `.pr-draft/`, `.pr-review/`) are created in the worktree where the work happens. `.git/info/exclude` is shared by all worktrees, so excluding them once covers every worktree.

## Finish

- Tell the user the worktree path and branch.
- Do not remove a worktree that has uncommitted or unpushed work or reports the user may still need. Offer `git worktree remove <dir>` when the work is done. Never use `--force` without asking.
