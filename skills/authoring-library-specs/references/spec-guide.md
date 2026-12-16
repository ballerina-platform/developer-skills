# The library specification guide

The guide is the single source of truth for a library Spec: document roles, normative language, document structure, the feature template, writing rules and the change process. It is merged in `ballerina-platform/ballerina-library`. **When this skill and the guide disagree, the guide wins.** Read all of it before writing or reviewing a Spec.

```sh
gh api 'repos/ballerina-platform/ballerina-library/contents/docs/library-specification-guide.md' --jq .content | base64 -d
```

If `gh` is unavailable, fetch `https://github.com/ballerina-platform/ballerina-library/blob/main/docs/library-specification-guide.md` (raw). Save a copy in `.spec-author/guide.md` for the run.

## Reference specification

The HTTP library Spec is the reference migration. Read it for the depth expected per feature, example density, and how rules, errors and diagnostics read in practice. Its content is HTTP-specific; it is not a template to copy.

```sh
gh api 'repos/ballerina-platform/module-ballerina-http/contents/docs/spec/spec.md' --jq .content | base64 -d
```

## Essentials (a reminder, not a substitute)

- Document: `# Specification: Ballerina <Name> Library`, header (_Owners_, _Reviewers_, _Created_, _Updated_, _Edition_), Introduction, Contents, 1 Overview, 2 Terminology, numbered feature sections, Security considerations, Static code rules, References.
- Feature template, in order: Description, Configuration (table: field, type, default, meaning incl. special values), Behaviour (numbered rules), Compile-time validation, Errors, Interactions, Examples.
- Normative: RFC 2119 words in capitals, and present-tense behaviour statements. Examples and notes are informative. Unspecified behaviour is marked _implementation-defined_ or _unspecified_.
- Do not copy signatures or doc comments; no tutorials or recommendations; one term per meaning; exact defaults.
- Headings: numbered with a trailing period (`#### 5.4.3. Behaviour`), unique; examples are leaf headings `Example: <topic>`; contents omit examples. Keep section numbers stable.
- No change history in the Spec; use `changelog.md`.
