# Claude Code additions

Additive to SKILL.md.

- Subagent decision: present it with the question tool; the first (default) option is "Use subagents". Spawn analysis subagents in parallel in one message, then verification subagents.
- Checkpoints: use the question tool for the area plan and for the "proceed to filing?" question.
- `<skill-dir>` is `${CLAUDE_SKILL_DIR}`.
- Long builds and listener programs: run in the background.
