# Claude Code additions

Additive to SKILL.md.

- Choosing the event: use the question tool with "Request changes" or "Comment" first according to the default, then "Edit findings", "Stop".
- For a large PR, review file groups with subagents in parallel and merge their findings into one `findings.json`; give each the checklists and the diff slice. Keep Spec-impact analysis in the main context.
- `<skill-dir>` is `${CLAUDE_SKILL_DIR}`.
- Worktree for builds: the EnterWorktree tool or `git worktree add`; remove it when done.
