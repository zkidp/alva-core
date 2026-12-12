# SPEC-AVAIL-00 — Phase A v2 Freeze

```text
status            : SPEC_AVAIL_PHASE_A_V2_READY_FOR_REVIEW
freeze_date       : 2026-08-24
branch            : zkidp/alva-research codex/spec-avail-00

protocol          : b494d24 (bytes + git object verified)
protocol_freeze   : 372e779a60cab7bdbcc9ad1f208fc1ef34425b28 (verified)
checking baseline : cd73ae8 (untouched)

pre-amendment indeterminate execution : c885c6b
  (HOLD_SPEC_AVAIL_PHASE_A_V2_SELECTION_INDETERMINATE; retained unchanged)
amendment commit                      : ea0f98a180bcaab29792ce3a7ade681e792a5cea
  (PHASE-A-V2-SELECTION-AMENDMENT.md + PHASE-A-V2-FINAL-SELECTION.md)
freeze_record_commit                  : recorded in the repository commit that
                                        adds this file
```

## Frozen manifest hashes

```text
candidate manifest v2 : 25893211E68BB6A8E0C4F8D000B243DC988D7E8C115A170C014A98BCBD26FF10
capture manifest v2   : F2CEADC7C0FD5A2D63D20FF444911C0A8881EFD45060D354CE0A3D178A9F4845
```

## Frozen selected identities (per-R7 bundle hashes, from pre-selection capture)

| workload | candidate | whole-bundle SHA-256 |
|---|---|---|
| W1 | C01 — `arran4/golang-ical#26` | `FCA4AC0CB5038066E1999D302410EE5F871AEA262A363D04127363D510E1429C` |
| W2 | C03 — `go-yaml/yaml#1071` | `CE0FA523380248FC99659083367B9A4C33D089C40EB4C9204D48A7F5260CF37E` |
| W3 | C04 — `BurntSushi/toml#451` | `125E147DA6EF4619FE6718570CA3D090EF67FD0BD65AAAA756868A5746D395A7` |
| W4 | C05 — `go-playground/validator#1575` | `2314B8BBBE847438D65990B74FDA541569F6C1969A02E1DCEB742F97CD12478F` |
| W5 | C06 — `validatorjs/validator.js#2863` | `505192B755295B0AC90A0EE82FF192DC3FC9F8BC781CC36E5AC4A29EE508C852` |
| W6 | C09 — `go-task/task#2972` | `D7FDC8F1B9DD4047753AC56FB9012DC4D541131F7038AAE56D8644A4B01696A1` |

Selected count: **6**. Distinct title-derived domains among selected: **6**
(>= 3, PASS).

## Preserved non-selected / screened-out captures

```text
non-selected eligible : C02 C08 C10 C11 (negative-selection provenance)
pre-pool screen-out   : C07 (question-form; capture retained)
```

All captured bundles C01–C11 remain in `phase-a-v2/bundles/` with member and
whole-bundle hashes; none was deleted or modified after selection.

## Freeze facts

```text
candidate_pool_size              : 10 (after QUESTION_FORM_SCREEN)
selected_count                   : 6
selected_distinct_domains        : 6
byte_capture_completed_before_selection : YES (all eligible candidates)
semantic_contents_used           : NO
specification_richness_considered: NO
checker_capability_considered    : NO
expected_bottleneck_considered   : NO
detailed_acceptance_semantics_read: NO
obligation_extraction_begun      : NO
phase_c_coding_begun             : NO
diagnostic_gates_evaluated       : NO
compiler_or_checker_modified     : NO
```

## Procedural record

The first mechanical selection attempt was indeterminate
(`HOLD_SPEC_AVAIL_PHASE_A_V2_SELECTION_INDETERMINATE`, `c885c6b`). Before
any bundle was unsealed or any outcome-bearing work began, a pre-outcome
selection amendment resolved Issue A (question-form screen, clarification of
the v1-recorded execution rule) and Issue B (S4-TIEBREAK-01, procedural
amendment). The final selection is mechanical: the earliest six S4-HIGH
candidates in the pre-existing 12-source enumeration order. The original
indeterminate record is retained and is not rewritten.

## Phase B entry conditions (unchanged frozen boundary)

```text
unseal W1-W6
-> verify each bundle hash FIRST against this freeze
   (else HOLD_SPEC_AVAIL_PHASE_B_PROVENANCE)
-> extract obligations from authoritative semantics only
-> atomic split + dedup + SOURCE_CONFLICT/AMBIGUOUS preservation
-> freeze complete obligation denominator
-> STOP (Phase C not started)
```

```text
SPEC_AVAIL_PHASE_A_V2_READY_FOR_REVIEW
```
