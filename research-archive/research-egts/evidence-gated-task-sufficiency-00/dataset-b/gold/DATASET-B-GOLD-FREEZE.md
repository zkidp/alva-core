# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — DATASET-B-GOLD-FREEZE

```text
status          : B_ORIGINAL_FINAL_GOLD_CONSTRUCTED — FROZEN
                  AWAITING PROTOCOL-OWNER PROMOTION REVIEW
authorization   : B_ORIGINAL_FINAL_GOLD_CONSTRUCTION_AUTHORIZED
date            : 2026-08-25
branch          : codex/evidence-gated-task-sufficiency-00
```

## Input authority

```text
clean replay RESOLUTION-RECORDS.json
  working-tree / validator (CRLF) : D0D042C6593A01CEB4D046F9393941B873EE492A26BD1FF58E8FFA5A4BFBB63D
  committed blob (LF)             : 4806A6139A7599AEB3F1B6D4E294F9D1C3787F5AA658B83B0567BA916E109955
clean replay SUBMISSION.md        : F2041A031DE246BE95CEA506C91C80BB59D73E68635E447020A2F735A7F388D0
clean replay commit               : 6b53a8e9bf7c025309e171d3e5a7faceba6e64f1
provenance repair commit          : 27e59b9e252ba3a755784b4ebecd537fa9ea3f3c
```

## B-ORIGINAL-FINAL-GOLD (mechanical promotion; no semantic change)

```text
A = NO_VALID_SEMANTIC_OBLIGATION                  = 45/186
B = VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED     = 70/186
C = BOUNDARY_BLOCKED_QUALIFYING                   = 71/186
D = UNRESOLVED                                    = 0/186
total                                            = 186/186

valid obligations : 186
dispositions      : ADOPT_ADJUDICATOR_1=5, ADOPT_ADJUDICATOR_2_BLIND=181,
                    THIRD_SYNTHESIS=0
```

## Per-domain counts (A/B/C/D)

```text
API/error semantics       : 5 / 7 / 9 / 0
build/tooling             : 3 / 10 / 11 / 0
configuration             : 7 / 4 / 10 / 0
data-structure/algorithm  : 6 / 6 / 5 / 0
date-time                 : 4 / 8 / 6 / 0
other                     : 6 / 7 / 9 / 0
security/privacy          : 4 / 6 / 12 / 0
serialization/parsing     : 6 / 13 / 1 / 0
validation                : 4 / 9 / 8 / 0
```

## Final artifacts (canonical committed-LF SHA-256)

```text
final/workloads/B001..B186.json      186 files (canonical semantic records)
final/FINAL-GOLD-HASHES.sha256       C2F922C958B035092E5064417F0FEF35F2097510E160E3A115ED6765869BBE75
final/FINAL-GOLD-MANIFEST.json        E8C4EDAB46871CE6778DE594D0FA38157658C2C198EA151945CEB056822CD2BC
final/GOLD-AGGREGATE.json             8F76D02E5EF522D2E164F002CA363DACC6762B3B70D492C2CED2553792DBBF92
final/GOLD-AGGREGATE.md               D9E6C7F24D551084CD413CBB5CC231BD3ADFC3651850DA94ED51AF1105AB8ACC
final/GOLD-AUDIT.json                 8D23395F9C763E1E95FEABB6C32C26869B516A3D47A96F29B7FEA51060270BB3

verification : verify_b_final_gold.py PASS (enhanced)
  verifier SHA-256 : E4D0A9C692F2C4009B81EB28CCE7F3B285B4D734F82E4965A06DF6472C7C1663
  finalize SHA-256 : 4056E134B20E3577A9320B97DA5BBB967E40BDA18B71737C3326EAFA5E842312
  records=186; counts=A:45,B:70,C:71,D=0; valid_obligations=186
  field-level promotion verified for every record (semantic fields ==
  resolver-clean; gold metadata == input manifest)
  manifest per-entry metadata; aggregate n/class/fractions/per-domain/
  disposition counts (THIRD_SYNTHESIS explicitly 0); pre-resolution
  agreement/kappa; GOLD-AGGREGATE.md; audit provenance - all PASS
  source identity pins machine-independent (committed-LF canonical,
  working-tree CRLF accepted as known variant)
```

```text
Repair note (27e59b9 -> this commit):
  - GOLD-AGGREGATE.json resolution_disposition_counts now explicitly
    includes THIRD_SYNTHESIS: 0 (data unchanged; completeness only);
  - verify_b_final_gold.py enhanced (manifest metadata, aggregate full
    consistency, .md cross-check, audit re-verification, hash portability);
  - no final workload record bytes changed.
```

```text
Hash portability (committed-LF canonical identities):
  - FINAL-GOLD-HASHES / FINAL-GOLD-MANIFEST / GOLD-AUDIT pins re-derived
    from COMMITTED bytes (pin_final_gold_committed.py, SHA
    30604ACA8A6705F8C9BED41DF6FC856D34403256FF26F65950F4B44BBBEC3395);
    the pinned values equal the committed-LF identities, identical on any
    checkout;
  - explicit frozen identity sets for the two variant files:
      resolver-clean RESOLUTION-RECORDS  {committed 4806A613...,
                                         variant D0D042C6...}
      adjudicator-2-blind INITIAL-ADJUDICATION {committed 116AF287...,
                                         variant 5DB9843C...}
    known variants are frozen constants, never derived from the run
    machine;
  - verifier passes in BOTH working-tree mode and LF-sim mode
    (--lf-sim reads all inputs from committed bytes, simulating a fresh
    LF checkout).
```

## Construction discipline

```text
Mechanical promotion ONLY:
  - canonical semantic fields copied VERBATIM from resolver-clean
  - gold metadata (domain / repository_id / bundle_manifest_sha256) from
    the frozen input manifest
  - no semantic re-adjudication; no judgment change; missing source field
    -> HOLD (none occurred)
```

## Stage boundary

```text
transformability / O-SPAN / S-SPAN       : NOT AUTHORIZED
A/C construction / naturalness            : NOT AUTHORIZED
4-per-domain selection                    : NOT AUTHORIZED
MODEL-MANIFEST / PROMPT-REGISTRY / ANALYSIS-PLAN : NOT AUTHORIZED
model runs                                : NOT AUTHORIZED
```
