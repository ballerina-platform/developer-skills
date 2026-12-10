# Ballerina Library Skills

Agent skills for people who build and maintain Ballerina libraries: standard library packages, `bal` tools and handwritten connectors. They teach a coding agent the conventions of the Ballerina library repositories (Gradle builds, specs, changelogs, PR and review norms) so it can do real work in them safely.

The skills are plain markdown with small Python helper scripts. They run on any coding agent that supports skills. Agent-specific additions (for example Claude Code variables or its question tool) live in each skill's `agents/` folder and are additive.

Generated connectors are out of scope for the spec skills: their specification is the OpenAPI definition. Use the official `generating-connectors` skill for those.

## Skills

| Skill | Use it to |
|---|---|
| [`developing-ballerina-libraries`](skills/developing-ballerina-libraries) | Build, test, debug and change a library with the right Gradle commands for its implementation type (pure Ballerina, native, compiler plugin, tool). |
| [`authoring-library-specs`](skills/authoring-library-specs) | Write or rewrite `docs/spec/spec.md` from the implementation, following the library specification guide. |
| [`analyzing-spec-gaps`](skills/analyzing-spec-gaps) | Find gaps between the spec and the implementation, tests and docs, for a whole library (Repo mode) or one PR (PR mode). |
| [`filing-spec-gap-issues`](skills/filing-spec-gap-issues) | Turn an approved gap report into an epic, section issues and leaf issues on GitHub, linked as sub-issues. |
| [`submitting-library-prs`](skills/submitting-library-prs) | Prepare a PR: Conventional Commit title, template checklist, changelog, backports. |
| [`reviewing-library-prs`](skills/reviewing-library-prs) | Review a PR and draft one GitHub review with inline comments and one summary comment. |

## How they fit together

```
authoring-library-specs ──▶ analyzing-spec-gaps ──▶ filing-spec-gap-issues
        (spec)                (Repo mode)                (epic, sections, leaves)

developing-ballerina-libraries ──▶ submitting-library-prs ◀── analyzing-spec-gaps (PR mode)
        (change, build, tests)            (PR)                          │
                                                                        ▼
                                          reviewing-library-prs ◀── analyzing-spec-gaps (PR mode)
```

A spec is written once with `authoring-library-specs`. Gap analysis then compares it with the implementation. A rule counts as confirmed when its rule tests (a happy-path test plus a negative test where the rule can be violated) exist in the normal test suite; there is no separate conformance suite.

## Working rules every skill follows

- **Nothing leaves your machine without a yes.** Skills never push, open PRs, file issues or post review comments until you have seen the draft and confirmed.
- **Security findings are never public.** They are listed to you, marked non-public, and never put in issues, PR titles, bodies or comments.
- **Evidence over assertion.** Bugs are reproduced or labelled as read-only; builds are not claimed to pass unless they ran.
- **Separate git worktrees by default.** Agents work in a worktree next to your checkout, never in your working tree, so your branch and uncommitted changes stay untouched.
- **Gradle is the source of truth** for building and testing; `bal build` and `bal test` are for single tests and diagnosis.
- **Conventional Commit PR titles**, because the libraries squash and merge and the title becomes the commit message. The skill proposes the title; overriding the format needs a good reason.
- **Reviews never approve.** The skill drafts a review with the event you choose (comment or request changes); approving is yours.

## Installing

Clone the repository, then load it as a plugin or copy the skills into your agent.

```sh
git clone git@github.com:ballerina-platform/developer-skills.git
```

- **Claude Code, persistent:** inside Claude Code run `/plugin marketplace add ballerina-platform/developer-skills`, then `/plugin install ballerina-library-skills@ballerina-developer-skills`.
- **Claude Code, one session:** run `claude --plugin-dir <path to the clone>` from the library repository you are working in. The skills appear as `ballerina-library-skills:<skill name>`.
- **Any other agent:** copy or symlink the folders under `skills/` into the directory your agent reads skills from. The plugin manifest is `.claude-plugin/plugin.json`.

Requirements for the skills to be useful: the `gh` CLI authenticated for GitHub, `python3` (standard library only), and, for building libraries, the environment each library documents (JDK, Docker where tests need servers, and `packageUser` / `packagePAT` for GitHub Packages).

## Repository layout

```
.claude-plugin/plugin.json     plugin manifest
.claude-plugin/marketplace.json marketplace manifest
skills/<name>/
  SKILL.md                     short orchestrator, loaded when the skill triggers
  references/                  detail loaded on demand (per type, per topic)
  scripts/                     deterministic helpers (Python, standard library, tested)
  agents/<agent>.md            optional per-agent additions
  evals/trigger-evals.json     prompts that should and should not trigger the skill
GLOSSARY.md                    project vocabulary
docs/design.md                 design of the skill set
docs/adr/                      decisions that are hard to reverse or surprising
```

## Contributing

- Keep `SKILL.md` short; put detail in `references/` and link to it.
- Core text must work on any agent. Put agent-specific instructions in `agents/<agent>.md`.
- Deterministic work belongs in a script with tests. Run a skill's tests with `cd skills/<name>/scripts && python3 -m unittest discover -p 'test_*.py'`.
- Use the terms in `GLOSSARY.md`. Record a decision in `docs/adr/` when it is hard to reverse, surprising, and a real trade-off.
- Bump the version in `.claude-plugin/plugin.json` on every change.

## Status

Version 0.1.0. The skills have been tested at the script level and reviewed, but not yet exercised end to end on real library tasks.

## License

Apache License 2.0, the same as the other Ballerina repositories. See [LICENSE](LICENSE).
