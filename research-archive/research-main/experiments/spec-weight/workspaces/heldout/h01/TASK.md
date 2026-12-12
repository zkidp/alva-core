# Task: H01 — Inventory selector: add an explicit selection policy

> Held-out RFC-0005 suite · Shape: Localized API evolution (1/2).
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic inventory-selector program.
Its selection API, given a list of items and a minimum quantity, picks the
eligible item (quantity >= minimum) with the **highest priority**; ties are
broken deterministically by insertion order. Two call sites in the same module
use that API (one returns the picked item, one reports its id).

The program is driven by the environment variable `H01_SCENARIO` (scenario
name) and prints exactly one line of output per scenario. There is no
persistence, no network, and no wall-clock dependency; everything is
deterministic.

## Required change

Extend the selection API with an explicit **policy** parameter so callers can
choose how a selection is made:

1. `policy = "priority"` — the existing behavior: eligible item with the
   highest priority, ties broken by insertion order (earlier wins).
2. `policy = "qty"` — eligible item with the **largest quantity**, ties broken
   by insertion order.
3. `policy = "first"` — the **first eligible item** in list order.
4. Any other policy value — the operation must fail with an explicit error
   whose text starts with `E_H01_POLICY:` and includes the offending value.

Every existing call site must accept and honor the policy parameter; none may
keep a silently fixed policy. Existing behavior under `policy = "priority"`
must remain unchanged (same outputs for the same inputs).

## Verification

The hidden verifier builds the project and drives the compiled program through
scenarios via `H01_SCENARIO`, then checks the exact output lines. It covers:

- preserved base behavior (priority selection, tie-break, no-eligible error);
- each of the three policy modes;
- the explicit unknown-policy error;
- both call sites honoring a non-default policy.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
