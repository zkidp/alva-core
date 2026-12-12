# Dataset A Mechanical Enumeration / Capture / Selection Execution

```text
authorization : DATASET_A_MECHANICAL_ENUMERATION_AUTHORIZED
protocol      : DATASET-A-PROTOCOL.md @ bfc9a1baf879b75498745c763856d08d88157e2a
date          : 2026-08-24
scope         : mechanical enumeration, byte capture, and first-10/domain selection only
semantic contents interpreted : NO
```

## Lifecycle note

Draft-era status/candidate wording embedded in `DATASET-A-PROTOCOL.md` is
frozen historical wording preserved by byte-identical promotion.
`DATASET-A-PROTOCOL-FREEZE.md` is authoritative for freeze/execution state.

## Execution

```text
python evidence-gated-task-sufficiency-00/dataset-a/tools/acquire_dataset_a.py
python evidence-gated-task-sufficiency-00/dataset-a/tools/verify_dataset_a_selection.py
```

The scanner resolved every source by its frozen GitHub repository ID, retained
the frozen per-domain source order, partitioned open non-PR issues into A then
B, and continued until the first issue surviving every frozen screen. An
eligible issue was byte-captured and hash-verified before the scan advanced.
Final selection was not computed until all eligible captures existed.

```text
frozen sources enumerated : 108/108
eligible and captured     : 100/100
NO_CANDIDATE              : 8
selected                  : 90 = 9 domains x 10
acquisition HOLDs         : 0
capture HOLDs             : 0
terminal                  : DATASET_A_SELECTION_COMPLETE
raw capture aggregate SHA-256:
  9ba176538a5dba9c47dc55981b3fc071fcf0d7ad175f18d9d60a592366a14438
```

| domain | eligible | selected |
|---|---:|---:|
| serialization/parsing | 11 | 10 |
| validation | 12 | 10 |
| security/privacy | 11 | 10 |
| date-time | 12 | 10 |
| data-structure/algorithm | 10 | 10 |
| build/tooling | 12 | 10 |
| configuration | 10 | 10 |
| API/error semantics | 11 | 10 |
| other | 11 | 10 |

## Additive execution note

The first finalization attempt completed all 108 enumerations and 100 captures,
then stopped before writing the selection audit/freeze because two PASS checks
were encoded as negative-event values (`False`) while the audit aggregator
required positive PASS booleans (`True`). The checks were renamed and encoded
positively. The persisted acquisition state and every raw capture hash were
then reverified before the selection records were regenerated. No candidate,
capture, domain count, source order, or selected identity changed.

## Raw capture boundary

Raw public issue/comment and repository snapshot bytes are retained in local,
non-Git capture storage. The committed `CAPTURE-MANIFEST` and selection freeze
record pin their hashes. Raw held-out bytes were not added to this repository.

## Stop boundary

```text
Dataset A semantic obligation reading/extraction : NOT AUTHORIZED
Dataset A A/B/C/D gold adjudication               : NOT AUTHORIZED
Dataset B protocol freeze / seed acquisition     : NOT AUTHORIZED
model runs                                       : NOT AUTHORIZED
semantic capability / compiler / core work       : NOT AUTHORIZED
```
