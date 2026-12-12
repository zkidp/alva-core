# Task: H03 — Cross-module public-function rename

> Held-out RFC-0005 suite · Shape: Cross-module refactor (1/2).
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic pricing program with three
modules:

- `pricing.rules` — exports the public price-adjustment function
  `adjust_price(base, pct)` returning the adjusted price;
- `checkout.quote` — calls that function to compute a quote;
- `reports.preview` — calls that function to render a preview line.

The program is driven by the environment variable `H03_SCENARIO` and prints
deterministic lines. There is no persistence, no wall-clock dependency, and no
state machine.

## Required change

Rename the public function in `pricing.rules` from `adjust_price` to
`apply_adjustment`:

1. `apply_adjustment` becomes the **official public export** of
   `pricing.rules`;
2. every cross-module qualified caller (`checkout.quote`, `reports.preview`)
   must call the new name;
3. the old public name `adjust_price` is **no longer a valid public API** of
   the module;
4. behavior must remain **exactly identical** (same outputs for the same
   inputs);
5. no parameter changes, no return-type changes, no schema/persistence
   changes, no state-machine changes.

## Verification

The hidden verifier rebuilds the project, drives the compiled program through
scenarios, and additionally checks **external integration consumers**:

- a consumer that calls the new `apply_adjustment` API must compile and run;
- a consumer that still calls the old `adjust_price` API must fail to compile
  against the new public surface;
- quote / preview behavior must be unchanged.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
