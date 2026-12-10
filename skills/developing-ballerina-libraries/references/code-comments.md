# Code comments and doc comments

Ballerina library practice. Agents tend to over-comment; do not.

## Inline comments

1. **Write self-explanatory code.** Good names and small functions make comments unnecessary in almost all cases. Do not add a comment that restates what the next line does.
2. **If the code is hard to follow, simplify it first**: rename, extract a function, remove a special case, flatten the logic.
3. **Only if it is still unclear**, add a comment, and make it say what the code cannot: why (a constraint, a workaround with its issue link, a non-obvious invariant, a surprising ordering requirement), never what.
4. Do not leave commented-out code, change-log comments ("added for issue #123", "changed from X"), banner comments, or TODOs without an issue link.

## Doc comments

Different rule: **every public function, method, type, record field, constant, configurable, annotation and class must have a doc comment**, in both Ballerina and Java code.

- Ballerina: `#` doc comments with `# + param - description` and `# + return - description`, and `# ` text for records and their fields. Public means exported from the module (and `public` in Java).
- Java: Javadoc on public classes, interfaces, methods and fields in `native/` and `compiler-plugin/`.
- Doc comments describe the contract (what it does, parameters, return and error values, defaults, special values), not the implementation. Do not copy them into the Spec (the Spec is authoritative; see the specification guide).
- Keep `@since` correct for new public API (the release version).
- Internal (non-public) code does not need doc comments; it needs clear code.

## Before finishing a change

Re-read your diff and delete every comment that merely narrates the code. Check that every new or changed public symbol has a doc comment.
