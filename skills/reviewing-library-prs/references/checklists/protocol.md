# Protocol library checklist (http, grpc, websocket, graphql, tcp, udp, ...)

- **Spec:** rule IDs cited; claims in the Spec are true for every transport path (for example HTTP vs WebSocket upgrade errors, context-initializer errors in GraphQL); wording not wider than the behaviour.
- **Config:** every new field has a type, default and meaning for each special value; validated at listener and client init with `ListenerError` / `ClientError` / the specified subtype.
- **Behaviour:** dispatching precedence, status codes and error mapping, header spelling and wire formats, listener and client symmetry (a shared helper instead of copy-paste; a bug fixed in one must be fixed in the other).
- **Variants:** HTTP/1.1 and HTTP/2 where relevant; TLS and mTLS; streaming and back-pressure; timeouts and idle handling.
- **Tests:** integration tests in the right `ballerina-tests/*` suite, with negative cases; regression test fails on the base branch; unique ports; timeouts bounded; no 'kill and rerun' that masks failures.
- **Load and memory:** hot-path changes considered against `load-tests/`; memory trade-offs documented.
- **GraphQL specifics:** introspection and enum ordering, fragments and aliases, nullable and `decimal` coercion, execution per the GraphQL spec edition referenced; GraphiQL resource changes tested for headers.
- Windows build and GraalVM check pass.
