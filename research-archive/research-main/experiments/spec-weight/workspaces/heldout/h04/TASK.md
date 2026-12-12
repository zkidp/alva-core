# Task: H04 — Cross-module public interface split

> Held-out RFC-0005 suite · Shape: Cross-module refactor (2/2).
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic catalog program with three
modules:

- `catalog.model` — defines the public `Item` type, its constructor, and one
  **combined** public helper `adjust(item, qty_delta, price_delta)` that
  returns an item with both quantity and price adjusted;
- `orders.build` — calls the combined helper with a quantity delta (price
  delta 0) to reserve stock;
- `invoice.render` — calls the combined helper with a price delta (quantity
  delta 0) to render a line.

The program is driven by the environment variable `H04_SCENARIO` and prints
deterministic lines. There is **no persistence** (no serialization, no version
marker, no restart, no old-state migration), no wall-clock dependency, and no
state machine.

## Required change

Split the combined public helper in `catalog.model` into **two explicit
public operations**:

1. `adjust_qty(item, qty_delta)` — adjusts only the quantity;
2. `adjust_price(item, price_delta)` — adjusts only the price.

Additionally:

- both new operations become official public exports of `catalog.model`;
- `orders.build` migrates to `adjust_qty`;
- `invoice.render` migrates to `adjust_price`;
- the old combined `adjust` is **no longer a valid public API**;
- the `Item` type and its constructor contract stay unchanged (no new fields,
  no field renames);
- behavior must remain **exactly identical** (same outputs for the same
  inputs).

## Verification

The hidden verifier rebuilds the project, drives the compiled program through
scenarios, and additionally checks **external integration consumers**:

- consumers calling `adjust_qty` and `adjust_price` must compile and behave
  correctly;
- a consumer still calling the old combined `adjust` must fail to compile
  against the new public surface;
- order / invoice behavior must be unchanged.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
