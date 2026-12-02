# Ballerina Library Skills

Agent skills that help developers build, analyse, submit and review Ballerina libraries (standard library packages, tools and connectors).

## Libraries

**Library**:
A Ballerina package maintained in its own repository, built with the Gradle wrapper.
_Avoid_: Module, project

**Implementation type**:
How a Library is built: Pure Ballerina, Native, Compiler plugin, or Tool. The first three build on each other: Native is Ballerina plus Java, and Compiler plugin is Native plus a compiler plugin (a compiler plugin without Native code is possible but rare).
_Avoid_: Package type

**Pure Ballerina library**:
A Library with only Ballerina sources and no Java or native code.

**Native library**:
A Library whose runtime has Java code in a `native` Gradle submodule.

**Compiler plugin library**:
A Library that ships a compiler plugin, with `compiler-plugin` and `compiler-plugin-tests` Gradle submodules.

**Tool**:
A Library that extends the `bal` command line. It is a near-empty Ballerina package plus Java.

**Functional category**:
What a Library is for: Protocol library, Generated connector, Handwritten connector, or Tool.
_Avoid_: Library type (ambiguous with Implementation type)

**Protocol library**:
A Library implementing a network protocol (HTTP, GraphQL, gRPC, WebSocket). It has a Spec.
_Avoid_: Protocol connector

**Generated connector**:
A connector to a third-party vendor generated from an OpenAPI definition. The OpenAPI definition is its spec, so Spec gap analysis does not apply.

**Handwritten connector**:
A connector to a third-party vendor written by hand rather than generated.

## Spec and gaps

**Spec**:
The normative document (`docs/spec/spec.md`) describing a Library's behaviour, written with the spec-authoring skill.

**Spec change**:
A pull request change that alters behaviour described by the Spec. It must include the Spec update and rule tests for the changed behaviour.

**Spec rule**:
One checkable statement in the Spec, identified by its section and rule number.
_Avoid_: Requirement, claim, statement

**Confirmed rule**:
A Spec rule backed by its rule tests in the existing suite. There is no separate conformance suite.

**Rule tests**:
The tests that together back one Spec rule: at least one happy-path test, plus at least one negative test whenever the rule can be violated (errors, validation, MUST NOT). A rule with only some of them is partially confirmed and counts as a gap.
_Avoid_: Conformance test (suggests a single test or a separate suite)
_Avoid_: Verified rule, covered rule

**Spec gap**:
Any difference between the Spec and the Library: an implementation bug, a Spec error, or a Spec rule that is not a Confirmed rule.
_Avoid_: Spec violation, discrepancy

**Conformance coverage**:
The share of Spec rules that are Confirmed rules. The target is at least 80%.

**Gap analysis**:
The process of finding Spec gaps. It runs in Repo mode or PR mode.

**Repo mode**:
Gap analysis of a whole Library against its whole Spec.

**PR mode**:
Gap analysis scoped to the Spec rules a pull request touches, so the PR introduces no new Spec gap.

**Gap report**:
The local document a Gap analysis writes first: overview, summary table with score, then one section per Spec section group, each listing its gaps.

**Epic**:
The single GitHub issue created from a Gap report. It tracks one Section issue per area.

**Section issue**:
A GitHub issue for one area of the Spec, a sub-issue of the Epic.
_Avoid_: Area issue, tracking issue

**Leaf issue**:
A GitHub issue for one individual Spec gap, or one aggregate of gaps, a sub-issue of a Section issue.
_Avoid_: Bug issue

**Security finding**:
A Spec gap with a security or vulnerability impact. It is never filed as a public issue; it is listed to the user, marked as non-public, and handled by them outside GitHub issues.
_Avoid_: Security issue
