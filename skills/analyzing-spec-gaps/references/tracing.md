# Tracing a rule to the implementation

For each rule, find where it is implemented, where it is tested, and where it is documented. Use the type's sources (detect it with `developing-ballerina-libraries` `detect_type.py` if available).

| Rule kind | Look at |
|---|---|
| Config row (field, type, default, special values) | the record in `ballerina/*.bal` for the declared default; **where the field is consumed** (Ballerina `init`, native code) for special values and conversions (units, rounding, clamping). The default in the record and the effective default often differ. |
| Behaviour rule | public entry points in `ballerina/**/*.bal`, then `native/src/main/java` for externals, then delegated JDK or runtime APIs. |
| Error row | where the error is created; whether it is returned, logged, panics, or becomes a response. Check `is` vs `trap` (see verification.md). |
| Compile-time / static code rule | `compiler-plugin/` diagnostic enums, and the code that **reports** each code (a code defined but never reported is a gap). Check both directions: Spec says rejected and plugin does not, and plugin rejects what the Spec does not mention. |
| Interaction rule | ordering code (wrappers, pipelines), then verify by running. |
| Tool (CLI) rule | picocli command classes, then expected-output fixtures. |

## Tests

If `.spec-author/rule-tests.md` exists (from `authoring-library-specs`), use it as a starting point and verify each row. Search, in order: `ballerina/tests/`, `ballerina-tests/*/tests/`, `native/src/test`, `compiler-plugin-tests/`. Look for `// spec:` comments first, then match by identifiers from the rule (`rules.json` `identifiers`) and by behaviour. Record test names with the file.

## Docs and examples

Check doc comments, `ballerina/README.md` or `Module.md`, and `examples/` for statements that contradict the rule. A contradiction is `spec-text` if the code matches the Spec, else part of the bug.

## Rule batching

Many config rows are trivial. You may assess simple rows (default value only) together, but each still gets its own `verdict` and `test_status` in `rules.json`.
