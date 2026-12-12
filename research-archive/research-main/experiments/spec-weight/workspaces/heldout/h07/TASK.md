# Task: H07 — Persisted task status: add a variant with full backward compatibility

> Held-out RFC-0005 suite · Shape: Persistence/schema (1/2).
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic persisted task-status module
(`h07.store`). The status is an enum with two variants that map to a string
**persistence encoding**:

```text
Pending   -> "P"
Completed -> "C"
```

The module provides `encode_status` (status -> encoding), `decode_status`
(encoding -> status, failing explicitly on unknown encodings), and
`render_status` (status -> display projection). The program is driven by the
environment variable `H07_SCENARIO` and prints deterministic lines.

## Required change

Add a new variant `Skipped` to the status enum and extend the full persistence
contract for it:

```text
Pending   -> "P"
Skipped   -> "S"
Completed -> "C"
```

Requirements:

- `encode_status(Skipped)` returns `"S"`;
- `decode_status("S")` returns `Skipped` (round-trips);
- v1 encodings `"P"` / `"C"` still decode correctly (backward compatibility);
- an unknown encoding still fails explicitly with an error whose text starts
  with `E_H07_INVALID:`;
- `render_status(Skipped)` returns a new projection; `render_status` for
  Pending/Completed is unchanged;
- no new record field; no missing-field default; no next-write schema
  upgrade.

## Verification

The hidden verifier drives the compiled program through scenarios and checks
exact output lines: new-variant encode/decode/round-trip, old-format
compatibility, invalid-encoding rejection, and projection preservation.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
