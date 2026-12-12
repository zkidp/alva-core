# P7 — Treatment-Fidelity Gate Draft

**Record:** `E5_P7_TREATMENT_FIDELITY_GATE_DRAFT_01`

## Goal

Every candidate admitted to the future repaired-migrate study must pass a bidirectional mechanical fidelity gate before model evaluation. This gate is a formalization of the P4 protocol with `migrate_signature`-specific postconditions.

## Valid canonical invocations

For each migrated function and call site derived from the reference:

- executor accepts the invocation;
- the function parameter list gains `(param <name> (prim i64))` regardless of inline or multiline formatting (explicit regression for the E5 defect);
- every call site is updated with the required `(int <arg>)`;
- unrelated functions and call sites are unchanged;
- `alva project check` passes;
- resulting AIR semantic hash equals the canonical affordance reference hash;
- identical outcomes on 3 disposable copies (determinism).

## Invalid invocations (must reject / fail closed)

- wrong target function or entity;
- type-incompatible parameter (non-i64);
- impossible or out-of-domain transformation (e.g., unknown module, missing symbol, impossible param value);
- any invocation that would produce a success without the intended semantic state change.

A tool that returns success for every invocation fails the gate.

## Failure handling

- Candidate-local failure → hold that candidate; do not weaken the rule and do not admit.
- Systematic failure across candidates → shared tooling defect; fix shared implementation and re-run the gate before any model session (requires separate authorization).

## Recording

Gate output per candidate: canonical invocation log, invalid-invocation log, determinism log, and convergence hashes — all frozen before formal admission.

## Status

Draft for the future study; no repair performed here.
