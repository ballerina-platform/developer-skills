# Claude Code additions

Additive to SKILL.md.

- Checkpoint questions: use the question tool (at most four per call), grouped by feature, recommended option first.
- Large libraries: spawn one subagent per feature group in report mode, after the user accepts the proposal (offer subagents as the default option). Give each the absolute paths of the references.
- Long builds and listener programs: run in the background and read the result on notification.
- Scratch packages go in the session scratchpad directory when one exists.
