# SPEC-AVAIL-00 — Phase A v2 Selection Audit

## Counts (prospective v2)

```text
candidate source entries       : 12
mechanically eligible pool     : 11  (C01-C11)
pool under v1 question-form
screen (issue A reading 2)     : 10
selected                       : 0  (selection indeterminate)
captured bundles preserved     : 11 (all eligible, incl. any later screen-out)
screened out before pool       : 1  (go-co-op/gocron, no qualifying issue)
```

## Ordering audit (capture before selection)

```text
candidate enumeration  : 2026-08-23T13:56 UTC window (all 12 sources)
byte capture           : completed for all 11 eligible, timestamps
                         13:56:33Z .. 13:56:48Z (see CAPTURE-MANIFEST.md)
selection attempted    : AFTER capture, from CAPTURE-MANIFEST/CANDIDATE-
                         MANIFEST metadata only -> INDETERMINATE, stopped
```

No candidate was captured "because it was selected"; every eligible
candidate was captured before any selection judgment was recorded.

## Frozen-boundary audit

| check | result | evidence used |
|---|---|---|
| candidate pool 8-10 eligible | **INDETERMINATE** | 11 by mechanical screen; 10 under v1-recorded question-form screen (issue A) |
| exactly 6 selected | **NOT APPLICABLE** | S4-HIGH set = 7 with no frozen tie-break (issue B) |
| >=3 semantic domains | N/A (no selection) | all seven HIGH candidates have distinct title-derived domains |
| pre-T0 provenance available | PASS | last commit strictly before issue creation pinned + captured for all 11 |
| acceptance material existence checked without contents | PASS | filename-only repository-tree inventory |
| captured bundle preservability | PASS | per-member + per-bundle SHA-256 for all 11 (CAPTURE-MANIFEST.md) |
| semantic contents used for selection | **NO** | title/metadata only |
| specification richness considered | **NO** | no such field exists |
| checker capability/checkability considered | **NO** | Phase-C fields absent |
| expected bottleneck/diagnostic outcome considered | **NO** | no prediction fields |
| implementation artifact contents inspected | **NO** | repository bytes archived but never opened for selection |
| detailed acceptance semantics inspected | **NO** | only existence detected |
| obligation extraction begun | **NO** | Phase B not started |
| diagnostic gates evaluated | **NO** | Phase D not started |

## Negative-evidence preservation

All 11 captured bundles remain in `bundles/` with full hashes. No bundle was
deleted because it looked rich/poor or because a checker might pass/fail it.
If the protocol owner later resolves issues A/B and selects six, the
remaining five stay as negative-selection provenance.

## Input provenance

```text
protocol bytes verified : PROTOCOL.md 31B6A1B2… (git b494d24)
selection rule bytes    : WORKLOAD-SELECTION.md D19CC63B… (git 372e779)
candidate manifest v2   : CANDIDATE-MANIFEST.md 25893211… 
capture manifest v2     : CAPTURE-MANIFEST.md F2CEADC7…
capture tool            : tools/capture_pool_v2.py
checking baseline       : cd73ae8 (unchanged; not touched)
```
