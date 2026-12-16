# Tool (bal CLI) checklist

- Expected-output fixtures (`expectedGenCode`, `expectedSchemas`, ...) are updated deliberately; review the fixture diff itself, not only the code diff.
- Generated code correctness: string-literal escaping, media types with parameters (`application/octet-stream; qs=0.9`), name sanitisation, overwrite behaviour.
- Parser or option changes are checked across every call site that builds those options.
- Diagnostics have stable codes and tests; messages and exit codes follow the CLI design guide.
- Javadoc and the PR description match the behaviour.
- Cross-platform: path separators, TOML escaping, quoting.
- Version bumps: the tool package version and dependents (for example `Update openapi package version` pairs, dev-tools dependency updates) are consistent.
- `BalTool.toml` template and CLI jar path intact.
- A Spec, if the tool has one, is updated for behaviour changes; most tools have none yet (do not demand one in this PR; suggest a follow-up).
