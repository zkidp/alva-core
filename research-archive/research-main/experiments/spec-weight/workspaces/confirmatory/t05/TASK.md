# Task: T05 — Warehouse inspection: add a recheck transition to the state machine

> CONFIRMATORY-01 held-out suite · Wave 3 · Shape: state-machine change.
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic warehouse-inspection module
(`t05.inspect`). Each inspection has an `id` and a `state`:

```text
pending -> checked -> approved
                  -> rejected
```

An inspection is driven by a sequence of events, processed one at a time:

- `start` moves `pending` to `checked`;
- `pass` moves `checked` to `approved`;
- `fail` moves `checked` to `rejected`;
- any event in any other state is **rejected** (the inspection stays in its
  current state), and an unknown event is rejected as well.

The driver prints `STATE <id> <state>` after each accepted event and
`REJECT <event>` after the first rejected event (then stops). The program is
driven by the environment variable `T05_SCENARIO` and prints deterministic
lines.

## Required change

Introduce a **recheck transition**: a `rejected` inspection may be sent back
to `checked` via a new event `recheck`.

All existing rules must keep their exact behavior:

- `start` on `pending` is the only legal `start`;
- `pass` is legal **only** on `checked` — in particular a `rejected`
  inspection must still reject `pass` (no jump to `approved`);
- `fail` is legal **only** on `checked`;
- `recheck` is legal **only** on `rejected` — it must be rejected on
  `pending` and on `approved`;
- unknown events are still rejected.

The `STATE <id> <state>` / `REJECT <event>` output formats and the
stop-on-first-rejection behavior must not change.

## Verification

The hidden verifier drives the compiled program through event sequences via
`T05_SCENARIO` and checks exact output lines: a valid chain, preserved
illegal jumps (including rejected -> approved), the new recheck chain
(rejected -> checked -> approved), a recheck loop, and recheck rejection on
non-rejected states.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
