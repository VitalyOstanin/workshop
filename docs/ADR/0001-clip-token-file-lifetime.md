# ADR-0001 — Keep clip-token files until manual deletion

## Contents

- [Status](#status)
- [Context](#context)
- [Decision](#decision)
- [Consequences](#consequences)

## Status

Accepted

## Context

[clip-token](../../tools/clip-token/README.md) prints a file path for a
separate program to use. That program may start after clip-token exits
and may read the file more than once. The command cannot tell when the
last read has finished.

## Decision

Create a separate file for each token in a private directory. Print only
the path on success. Keep the completed file until the user deletes it,
even if writing the path to standard output fails. In that case, report
the path on standard error and exit with an error.

## Consequences

Consumers can reopen the same path without racing a cleanup timer.
A new invocation leaves earlier files intact.

The token remains on disk in plaintext. File permissions restrict access
by other users, but processes running as the same user can read it.
The user must delete each file after its last use. Deleting the file
does not clear the clipboard or its history.
