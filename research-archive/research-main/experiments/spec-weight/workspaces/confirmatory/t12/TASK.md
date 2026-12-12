# Task: T12 — Shipping quote: propagate a new discount rule to all dependents

> CONFIRMATORY-01 held-out suite · Wave 5 · Shape: derived invariant
> propagation.
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic shipping-quote module
(`t12.ship`). Packages have an `id`, a `zone` (`metro`, `regional`, or
`remote`), and a `weight`. A single derived value `discount(package)` is
computed from the zone:

```text
metro    -> 3
regional -> 1
remote   -> 0
```

Every downstream consumer uses this shared derived value: `quote` computes
`5 + weight*2 - discount`, `label` prints the zone/discount/total, and the
batch total sums the quotes. The program prints `QUOTE <id> <total>` and
`LABEL <id> <zone> <discount> <total>` per package, then `GRAND <sum>`; an
empty list prints `EMPTY`. It is driven by `T12_SCENARIO`.

## Required change

Change the **derivation rule** (in `discount` only): heavy packages
(`weight >= 10`) receive an additional discount of `2`:

```text
discount(package) = zone_discount + (weight >= 10 ? 2 : 0)
```

All downstream consumers must reflect the new rule consistently (they
already use the shared derived value; do not inline per-consumer copies).
The quote formula, label format, and `GRAND`/`EMPTY` behavior must not
change.

## Verification

The hidden verifier drives the compiled program through scenarios via
`T12_SCENARIO` and checks exact output lines: preserved light-package
behavior and the new heavy-package discount appearing consistently in
`QUOTE`, `LABEL`, and `GRAND`.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
