# BEHAVIORAL-ABSTRACTION-00 — Pressure Seed

> Discovery evidence only. This document records what motivated the packet
> and explicitly excludes that evidence from the confirmatory gate.

## Historical Paper-2 observations (discovery, not confirmatory)

```text
Policy → custom comparator
Event  → custom key
Event  → caller-parameterized collection operations
```

## Binding rule

```text
Historical Paper-2 evidence is discovery evidence only.
It does not count toward the new confirmatory gate.
```

Consequences:

- These observations may motivate the packet and inform terminology.
- They **must not** count toward the promotion gate in `GATES.md`.
- They **must not** be reused as held-out workloads in
  `WORKLOAD-SELECTION.md`.

## What the seed asks, and does not ask

The seed does **not** ask "can System L express caller-supplied behavior?" —
the read-only audit shows it partially can (dedicated inline binder forms,
natural-order sort, manual code, extern-Rust FFI).

The seed asks:

> When behavior must be **reused or parameterized** across call sites,
> operations, or data flow, do the existing dedicated forms, Fold, manual
> code, and FFI produce replicated, cross-workload **reusable-behavior
> pressure**?
