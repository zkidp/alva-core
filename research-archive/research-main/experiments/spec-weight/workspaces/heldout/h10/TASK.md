# Task: H10 — Configuration resolver: selective recovery policy

> Held-out RFC-0005 suite · Shape: Error-handling evolution (2/2).
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic configuration resolver
(single module `h10.profile`). Profiles have an id, a value, and a state
(`ok` / `malformed` / `internal`). `resolve_value(profiles, key)` returns the
value of an `ok` profile. The result type is already `result string string`;
**do not change any return type**. The current policy is coarse: **every**
non-ok outcome silently recovers to the deterministic default `"unknown"` —
including malformed and internal failures.

The program is driven by the environment variable `H10_SCENARIO` and prints
deterministic lines.

## Required change

Introduce a **selective recovery policy**:

```text
missing key             -> recover with the deterministic default "unknown"
malformed value         -> propagate  E_H10_INVALID: <key>
internal failure        -> propagate  E_H10_INTERNAL: <key>
```

Requirements:

- the default fallback may be used **only** for a missing key;
- malformed / invalid values must **not** silently fall back;
- internal failures must **not** be masked by the default;
- success inputs must keep the real value (must not always return the
  default);
- a recovered result is observable: it returns exactly `"unknown"` (the
  deterministic default), distinguishable from any real profile value.

## Verification

The hidden verifier drives the compiled program through scenarios and checks
exact output lines: success value, missing-key recovery, malformed
propagation, internal propagation, and the absence of silent fallback on
non-missing failures.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
