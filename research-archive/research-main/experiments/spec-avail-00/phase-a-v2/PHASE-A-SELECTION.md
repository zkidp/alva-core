# SPEC-AVAIL-00 — Phase A v2 Selection (Status)

> Status: **HOLD_SPEC_AVAIL_PHASE_A_V2_SELECTION_INDETERMINATE**
>
> The frozen selection rules (WORKLOAD-SELECTION.md S1–S6, verified bytes
> `D19CC63B…`) cannot be applied mechanically to the prospective v2 pool.
> Two protocol-visible conditions are indeterminate (below). This record
> does NOT select six workloads; it documents the failed mechanical
> application and preserves the full captured pool as negative/positive
> provenance.

## S1–S6 application (mechanical)

```text
S1  pool from pre-existing non-Alva-authored material        PASS (12 public repos)
S2  8-10 eligible before selection                          INDETERMINATE (see issue A)
S3  exactly 6 selected                                       NOT APPLICABLE (see issue B)
S4  selection criteria                                       NOT APPLICABLE (see issue B)
S5  non-selected preserved                                   PASS (all 11 captures preserved)
S6  final six + per-R7 bundle hashes at freeze               NOT APPLICABLE
```

## Issue A — pool size: 11 eligible vs frozen bound 8–10

The verified collector screen (`build_candidate_pool.py` JUNK regex) applied
prospectively yields **11 eligible** candidates (C01–C11); only
`go-co-op/gocron` is screened out (no qualifying open issue). That exceeds
S2's upper bound of 10.

The 11th candidate is `scylladb/go-set#18`: "Possible to do zero allocation
for this too? https://github.com/VictoriaMetrics/fastcache". It is a
question-form title; the v1 manifest recorded the same repository as OUT
under the "bounded/JUNK title screen (`cut ...?` / question-form title)".
The mechanical JUNK regex does NOT catch this title (the `?` is not at
end-of-title), so two readings exist:

```text
reading 1 (mechanical regex only):  11 eligible  -> S2 FAIL (pool > 10)
reading 2 (v1-recorded bounded/JUNK
          screen incl. question-form): 10 eligible -> S2 PASS (pool = 10)
```

## Issue B — S4-HIGH set exceeds six, no frozen tie-break

Even under reading 2 (10 eligible), applying the v1-recorded S4 title-only
completeness rubric yields **7 HIGH** candidates, each in a distinct
title-derived domain:

| HIGH | candidate | title-derived domain |
|---|---|---|
| 1 | C01 golang-ical#26 | calendar serialization / jCal RFC 7265 |
| 2 | C03 go-yaml#1071 | serialization / multiline whitespace |
| 3 | C04 BurntSushi/toml#451 | configuration syntax / duplicate-key validation |
| 4 | C05 go-playground/validator#1575 | validation / error propagation |
| 5 | C06 validatorjs#2863 | datetime validation / RFC3339 |
| 6 | C09 go-task#2972 | remote include / credential masking |
| 7 | C11 go-sqlite3#1447 | database statement cache / schema-change consistency |

MEDIUM: C02 (Python 3.15 docs build), C08 (patch_fromText line breaks),
C10 (term.Terminal test utility). LOW: C07 (question-form) under reading 1.

WORKLOAD-SELECTION.md S3 requires exactly 6; S4 lists only domain
distinctness, pre-T0 preservability, acceptance existence, bounded scope,
task completeness, and temporal provenance. All seven HIGH candidates
satisfy those criteria with distinct domains, and no frozen tie-break
reduces 7 → 6. The v1 tie-break ("six HIGH already satisfy domain
distinctness") applied only because v1 had exactly six HIGH titles.

## Freeze facts

```text
eligible_captured              : 11 (all byte-captured before selection)
selected_count                 : 0 (not selected — rule indeterminate)
semantic_contents_used         : NO
specification_richness_used    : NO
checker_capability_used        : NO
expected_bottleneck_used       : NO
acceptance_semantics_read      : NO
obligation_extraction_begun    : NO
phase_c_coding_begun           : NO
diagnostic_gates_evaluated     : NO
compiler_or_checker_modified   : NO
```

## What a protocol owner must decide (either/both)

```text
1. Which screen governs S2: the mechanical JUNK regex (11 eligible, S2
   violated) or the v1-recorded bounded/JUNK screen including question-form
   titles (10 eligible, S2 satisfied)?
2. If the pool is 10: which frozen criterion (or frozen amendment) reduces
   the seven S4-HIGH candidates to exactly six?
```

No selection is fabricated here; the captured pool is preserved in full for
either decision path.
