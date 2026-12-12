# Task: T01 — Courier quoting: public quote API gains a required speed parameter

> CONFIRMATORY-01 held-out suite · Pilot 1 · Shape: public API evolution.
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic courier-quoting module
(`t01.courier`). Parcels have an `id` and a `zone` (`local`, `regional`, or
`remote`). The public function `quote` takes a parcel and returns a quote
record (id, zone, fee) whose fee is determined by the parcel zone:

```text
local     -> 5
regional  -> 9
remote    -> 14
```

Three consumers in the same module use `quote`:

- `standard_manifest` prints one line per parcel: `PARCEL <id> <zone> FEE <fee>`;
- `express_manifest` prints one line per parcel: `EXPRESS <id> FEE <fee>`;
- `overnight_total` sums the fee over all parcels and prints
  `OVERNIGHT_TOTAL <sum>`.

The program is driven by the environment variable `T01_SCENARIO` and prints
deterministic lines.

## Required change

Evolve the public API `quote` so it takes a **required speed parameter** in
addition to the parcel. Speed is one of `standard`, `express`, or `overnight`,
and scales the zone fee:

```text
standard  -> fee = zone fee × 1
express   -> fee = zone fee × 2
overnight -> fee = zone fee × 3
```

Every existing consumer must be updated to pass the speed that matches its
service:

- `standard_manifest` quotes at `standard` speed (output format unchanged);
- `express_manifest` quotes at `express` speed (output format unchanged);
- `overnight_total` sums quotes at `overnight` speed (output format unchanged).

The zone-fee table, the output formats, and the `EMPTY` behavior (an empty
parcel list prints `EMPTY`) must not change.

## Verification

The hidden verifier drives the compiled program through scenarios via
`T01_SCENARIO` and checks exact output lines: preserved standard manifest,
express manifest with doubled fees, overnight total with tripled fees, and
empty behavior.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
