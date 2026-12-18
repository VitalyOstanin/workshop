# Architecture decisions

## Contents

- [When to write an ADR](#when-to-write-an-adr)
- [Decision log](#decision-log)

## When to write an ADR

Write an architecture decision record (ADR) when a choice has lasting
consequences and future maintainers need to understand the trade-off.
Examples include who controls the lifetime of sensitive data, changes to
a public interface, and dependencies that would be costly to replace.
Keep routine implementation details in the code and usage instructions
in the tool's README.

Use the next number and a short title. Describe the context, decision,
and consequences. Mark a proposal as Proposed and an adopted choice as
Accepted. After acceptance, preserve the title and rationale. If the
decision changes, link a new ADR from the old record's status and mark
the old one as superseded. Use Deprecated for a retired decision with
no replacement. Keep the log below in sync.

## Decision log

- [ADR-0001 — Keep clip-token files until manual deletion](0001-clip-token-file-lifetime.md) — Accepted
