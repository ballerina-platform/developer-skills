# What to inventory per library type

Inventory sources in addition to the common ones (all public `.bal` symbols including `modules/`, tests as evidence of intent, doc comments, README, examples, old Spec):

## Pure Ballerina
Public types, records (each field default), functions, classes, annotations, constants, enums, configurables.

## Native (Ballerina + Java)
Plus the behaviour behind each external function in `native/`, where configuration is read and converted (units, rounding, clamping), and delegated JDK or runtime APIs (their behaviour is the implementation; list each).

## Compiler plugin
Plus every diagnostic code with message and reporting condition (search where each is reported; a code defined but never reported is a finding), code actions, completion providers, and `bal scan` rules (`rules.json`). Spec section: compile-time validation, and Static code rules.

## Protocol libraries (http, graphql, grpc, websocket, ...)
Feature order as a user meets it: listener, service, dispatching, binding, responses, client, security. Include wire-format and header behaviour, lifecycle (start, stop, attach, detach) and state shared between connections.

## Handwritten connectors
Plus the wrapped SDK's behaviour where the connector delegates to it, authentication, connection and retry settings, and server-side requirements for tests (Docker).

## Tools (bal CLI extensions) — provisional
The library specification guide does not define a template for tools (a guide is requested in ballerina-platform/ballerina-library#9992). Until it does, use this mapping and tell the developer it is provisional:
- Commands, subcommands, options and arguments (from the picocli classes) as the Configuration tables.
- Behaviour: inputs accepted, validations, generated output rules (naming, layout, what is overwritten), exit codes.
- Errors: each error message or code and the condition that triggers it.
- Interactions: how commands combine, and with the Ballerina project (`Ballerina.toml`, `bal build`).
- Tests under `src/test/resources` (expected output files) are evidence of intent.
Cross-platform behaviour (path separators, TOML escaping) belongs in the rules.
