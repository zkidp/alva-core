# SEMANTIC-EVIDENCE-INGESTION-HELDOUT-01 — Phase A Freeze

```text
status            : PHASE_A_READY_FOR_REVIEW
freeze_date       : 2026-08-24
branch            : codex/semantic-evidence-ingestion-heldout-01
protocol_freeze   : PROTOCOL-FREEZE.md (1c0782c)
```

## Record hashes

```text
CANDIDATE-MANIFEST.md       : 69749689391D880FED87B01A47D99F97CC3302C88CDB030DEA46A3EDA90B2AA9
CAPTURE-MANIFEST.md         : FA27280D6D415E7D44041BF31128BCA9B8359C4357DC30A4EE6A5BD04AA9672E
PHASE-A-SELECTION.md        : 2CEF05EF3E89B93A1403D140C580ED3291976AAE8064169D29E29FC90FDEED1D
PHASE-A-SELECTION-AUDIT.md  : C635B5A5D08739E0AE6A261FB6546A4D029ACB182A1905A0A60157E2A5F16611
```

## Frozen facts

```text
eligible pool      : 9 (no upper bound; all retained)
selected           : 6 (W1..W6 = C01, C02, C03, C04, C05, C06)
selected domains   : 4 distinct (>=3); max 2/domain
captures           : 9/9 byte-captured before selection; hashes frozen in
                     CAPTURE-MANIFEST.md
NO_CANDIDATE       : 3 sources (go-password, carbon, koanf)
semantic use       : NO
interface use      : NO
implementation     : NO
compiler/checker/core change: NO
phase B            : NOT STARTED
```

## Phase-A freeze record

```text
The frozen deterministic selection function produced exactly six workloads
from nine eligible candidates in the fixed source order. No discretionary
tie-break was used; non-selected candidates (C07, C08, C09) are preserved
as negative provenance. NO_CANDIDATE sources are recorded with their
mechanical reasons.
```

## Stop condition

```text
Phase B (obligation extraction) is NOT authorized yet. Stop for
protocol-owner review of the Phase-A manifest / capture / selection /
freeze records.
```

```text
PHASE_A_READY_FOR_REVIEW
```
