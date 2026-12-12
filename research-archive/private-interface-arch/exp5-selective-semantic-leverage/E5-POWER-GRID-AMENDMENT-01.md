# E5 power-grid amendment 01

> Date: 2026-08-31
> Status: **DRAFT FOR PROTOCOL-OWNER REVIEW**
> Precondition: Grid-01 1224-OC execution valid; selector returned
> `HOLD_E5_POWER_GRID_INADEQUATE` / `HOLD_E5_NEUTRAL_GRID_INADEQUATE`

## 1. Why this amendment exists

The frozen Grid-01 candidate N range was too small:

```text
applicable total N: 30, 36, 45, 54, 60, 72  ->  no candidate passes
neutral total N:    18, 24, 30, 36           ->  no candidate passes
```

This is a **power-design grid inadequacy**, discovered by the preregistered
power simulation before any E5 candidate task was authored and before any
model outcome existed. It is not evidence about HYBRID efficacy, the exact
sign-flip test, or the E5 hypothesis; no such evidence exists yet.

The exact sign-flip test is **retained**: it passed weak-null size validation
(R2, 594/594), and at the upper grid bound N=72 the C2 detection and C3 H1
criteria already PASS. What remains inadequate is breadth discrimination
(C4/C5) for applicable and safety discrimination for neutral.

## 2. What is NOT changed

```text
primary test                       : RETAIN (exact task-level sign-flip)
detection / H1 thresholds          : RETAIN (Wilson lower >= .80)
false-breadth upper bound          : RETAIN (Wilson upper <= .10)
breadth floor +.10 / harm -.10     : RETAIN
neutral-safety boundaries          : RETAIN
replicates = 3                     : RETAIN
DGP / TEXT / HYBRID treatment      : RETAIN
calibration 1,000,000              : RETAIN
```

No threshold is weakened, no replicate is added, no test is replaced, and no
DGP is modified. The only substantive change is the **candidate N range**.

## 3. Grid-01 permanence

Grid-01 (config `80c2e731...`, execution commit `1eff5d1`) and its selector
HOLD are permanently retained as historical evidence. They are not deleted,
overwritten, or re-run. The OC-STATUS-COUNT-CORRECTION.md record keeps the
true `900 OK / 324 INFEASIBLE` counts attached to that commit.

## 4. Amended candidate N ranges

```text
applicable tasks per family:  27, 30, 33, 36, 40, 45, 50
applicable total N:           81, 90, 99, 108, 120, 135, 150

neutral tasks:                42, 48, 54, 60, 66, 72
```

These are **extensions only**. Grid-01 candidate Ns remain in the ascending
search order as already-failed history; the selector evaluates the full
ascending union:

```text
applicable: 30, 36, 45, 54, 60, 72, 81, 90, 99, 108, 120, 135, 150
neutral:    18, 24, 30, 36, 42, 48, 54, 60, 66, 72
```

The smallest passing N in this union is selected. A larger N is never chosen
while a smaller N passes.

## 5. Evidence merge

The amended selector consumes two frozen result sets:

```text
Grid-01 evidence (1eff5d1):
  POWER-OPERATING-CHARACTERISTICS-CONFIG.json (80c2e731...)
  OPERATING-CHARACTERISTICS-OUTPUT/POWER-SIMULATION-RESULTS.json

Amendment-01 extension evidence (to be generated under a future
content-bound authorization):
  POWER-OPERATING-CHARACTERISTICS-EXT-CONFIG-AM01.json
  extension POWER-SIMULATION-RESULTS.json
```

Each set is validated against its own config (exact scenario-ID set and
sequence, count, no duplicates, canonical scenario bytes, studies value)
before merging. The merged evaluation is:

```text
f(Grid-01 result bytes, Amendment-01 extension result bytes,
  R2 size evidence) -> smallest passing N (applicable / neutral)
```

No Grid-01 row is re-run or overwritten.

## 6. Stop boundary

If no candidate passes through applicable total 150 / neutral 72, the
selector again stops with `HOLD_E5_POWER_GRID_INADEQUATE` /
`HOLD_E5_NEUTRAL_GRID_INADEQUATE`. It does not automatically extend the grid
further. A further extension would require a new amendment and independent
review.

## 7. Selector requirements (pre-outcome)

The amended selector must be implemented and tested **before** the extension
OC outcome exists. It reuses the frozen P0-13 criterion logic and adds:

```text
- amended ascending N union
- dual-config validation (Grid-01 config + extension config)
- merged search over both evidence sets
- confirmation configs limited to the provisional pair
- identical confirm / multi-round / binding semantics
```

Synthetic fixtures must cover:

```text
- smallest passing N in the amended union
- Grid-01 HOLD retained while extension passes
- extension config/result mismatch -> HOLD
- merged evidence deterministic
```

## 8. Execution gating

```text
amended OC execution      : NOT YET AUTHORIZED
100k confirmation         : NOT AUTHORIZED
candidate authoring       : NOT AUTHORIZED
model calls               : NOT AUTHORIZED
```

Extension OC execution requires a new content-bound REQUESTED -> AUTHORIZED
chain bound to the extension config and this amendment.
