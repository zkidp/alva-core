# SPEC-AVAIL-00 — Phase A v2 Status

```text
status            : HOLD_SPEC_AVAIL_PHASE_A_V2_SELECTION_INDETERMINATE
date              : 2026-08-23 (capture) / 2026-08-24 (recorded)
branch            : zkidp/alva-research codex/spec-avail-00
protocol          : b494d24 (bytes verified; git object verified)
checking baseline : cd73ae8 (untouched)
```

## What is frozen (capture layer)

```text
eligible candidates captured : 11 (all byte-captured BEFORE selection)
candidate manifest v2 hash   : 25893211E68BB6A8E0C4F8D000B243DC988D7E8C115A170C014A98BCBD26FF10
capture manifest v2 hash     : F2CEADC7C0FD5A2D63D20FF444911C0A8881EFD45060D354CE0A3D178A9F4845
bundles                      : phase-a-v2/bundles/C01..C11 (member + whole-bundle SHA-256)
semantic interpretation      : NONE (capture and selection metadata-only)
```

Every bundle passed an independent re-verification pass (member hashes,
tar.gz<->tar consistency, recomputed bundle hash, issue/body/comments byte
consistency).

## What is NOT frozen (selection layer)

The frozen S1–S6 rule set cannot be applied mechanically to the v2 pool:

```text
Issue A  pool = 11 under the verified mechanical screen (S2 upper bound 10);
         = 10 only under the v1-recorded bounded/JUNK screen that also
         excludes question-form titles (go-set#18).
Issue B  S4-HIGH set = 7 candidates with distinct domains and no frozen
         tie-break to reach exactly 6.
```

Details and per-candidate completeness table:
`PHASE-A-SELECTION.md`. Boundary audit: `PHASE-A-SELECTION-AUDIT.md`.

## Terminal-status question

The execution authorization defined two terminal statuses:

```text
SPEC_AVAIL_PHASE_A_V2_READY_FOR_REVIEW
    -> requires the frozen rules to yield a selection; they do not.
HOLD_SPEC_AVAIL_PHASE_A_V2_PROVENANCE
    -> capture/provenance failure; capture/provenance is fully satisfied.
```

Neither fits: the blocker is a **protocol-rule indeterminacy**, not a
capture failure. This record therefore stops with a distinct status,
`HOLD_SPEC_AVAIL_PHASE_A_V2_SELECTION_INDETERMINATE`, pending a protocol-owner
decision on issues A and B. No six-workload selection is fabricated, no
rule is invented, and no v1 file is modified.

## Next step (protocol owner)

Decide issue A (screen standard) and, if the pool is 10, issue B (frozen
tie-break to six). On decision, the selection can be applied mechanically
to the already-captured bundles and frozen with per-R7 bundle hashes; the
non-selected captures remain as negative-selection provenance.
