## Purpose
> What problem does this change solve? Link the issue: `Resolves #<n>`.

## Changes
> Which skills, references, scripts or docs change, and why.

## Checklist
- [ ] PR title follows Conventional Commits (`type(scope): subject`)
- [ ] Script tests pass: `python3 -m unittest` in each changed `skills/*/scripts` folder
- [ ] `.claude-plugin/plugin.json` version is bumped
- [ ] Trigger or behavioural evals are added or updated for changed behaviour
- [ ] `SKILL.md` stays short; detail lives in `references/`
- [ ] Agent-specific content is only in `agents/<agent>.md`
- [ ] No secrets, tokens or real security findings in the change

> Mark an item that does not apply as `- [ ] ~~Item~~ N/A: reason`.

## How it was tried
> The library or PR the skill was run against, the prompt, and what happened. "Not run" is fine, but say so.
