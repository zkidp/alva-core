# Task: T11 — Order codes: accept separator variants and normalize to canonical form

> CONFIRMATORY-01 held-out suite · Wave 5 · Shape: validation / normalization
> change.
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic order-code module
(`t11.codes`). An order code has one uppercase letter (`A`, `B`, or `C`)
followed by exactly three digits, e.g. `A123`. The current `normalize`
accepts **only the canonical form** and rejects everything else: empty ids,
wrong length, non-digit suffix, unknown letter, or any separator. Invalid
codes produce `E_T11_INVALID: <code>`.

The program is driven by `T11_SCENARIO` and prints deterministic lines:
`NORM <input> <canonical>` for valid codes and `BAD <input>` for invalid
ones.

## Required change

Extend `normalize` to accept the code in **multiple legitimate written
forms** and canonicalize them:

```text
A123   (canonical)
A-123  (dash separator)
A 123  (space separator)
```

all normalize to `A123` (separators removed, letter prefix kept). The
canonical form must be unchanged, and **every malformed input must still be
strictly rejected**: empty, wrong length, missing/unknown letter prefix,
non-digit suffix, or any other separator mix that does not reduce to a valid
code.

## Verification

The hidden verifier drives the compiled program through scenarios via
`T11_SCENARIO` and checks exact output lines: preserved canonical
normalization, accepted dash/space variants, and strict rejection of
malformed inputs.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
