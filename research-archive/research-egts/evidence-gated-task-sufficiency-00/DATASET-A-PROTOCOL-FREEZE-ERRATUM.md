# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — DATASET-A-PROTOCOL-FREEZE-ERRATUM

```text
type   : provenance / hash-record correction only (additive P1)
date   : 2026-08-25
branch : codex/evidence-gated-task-sufficiency-00
scope  : the recorded SHA-256 list in DATASET-A-PROTOCOL-FREEZE.md
original freeze record : DATASET-A-PROTOCOL-FREEZE.md (bfc9a1b; kept as
                         history, NOT modified)
```

## Does NOT change

```text
Dataset A protocol bytes
Dataset A source universe
Dataset A selection
Dataset A gold
Dataset A verdict
Dataset B disjointness result
```

## Hash-record correction

```text
DATASET-A-PROTOCOL.md
  original recorded SHA-256 : 42ae049e420f20be88ac26ea5b7c0c07e5af9ac369b69ab8854ef4eb7678dd98
  actual committed-byte SHA : CDD262779AB33989E970BB806882B8923C679D876468E676EEC57BEB89876BE0

SOURCE-IDENTITY-AUDIT.md
  original recorded SHA-256 : d54a41276cc2e4662319aef6d9f1712cb7ced69d1fb88dacb51256360e98d21d
  actual committed-byte SHA : 830B7BA825FCD128280E7878B863C2355EFCC8FC27CAB29BD916789E260D985A

SOURCE-IDENTITY-AUDIT.json
  original recorded SHA-256 : 5292b0368e86ab79c96ae383628b15c3691a61734d4120201656e190a81be184
  actual committed-byte SHA : BE35D2A911FE59E8963E7347ADE0F0C9357992079E087D9A98CC28E287E3AACD
```

```text
actual committed-byte SHAs are computed from git blobs
(git cat-file) at the A protocol freeze commit bfc9a1b (and unchanged
through af6613d), which is the authoritative byte identity per this
repository's discipline.

Independent verification:
  DATASET-A-PROTOCOL-DRAFT.md blob (edfde2c) == DATASET-A-PROTOCOL.md blob
  (bfc9a1b) == CDD262779AB33989E970BB806882B8923C679D876468E676EEC57BEB89876BE0
  => the byte-identical promotion claim in the freeze record is valid.

Cause:
  the three recorded values are not reproducible from any committed byte
  state at bfc9a1b..af6613d; they are attributed to a working-tree /
  line-ending provenance discrepancy (Windows checkout), the same class of
  artifact previously noted for the Dataset A gold verifier.
  The protocol-owner ruling hash (c3ccd6b9...) recorded in the same freeze
  record matches its committed blob and is unaffected.
```

## Consequence

```text
This erratum corrects the recorded SHA-256 list only. No semantic value,
freeze decision, or downstream record is changed. The Dataset B freeze
record (00fc58e) pins the actual committed-byte identity of
SOURCE-IDENTITY-AUDIT.json (BE35D2A9...) as the Dataset A disjointness
base; this erratum makes the A-side record consistent with that pin.
```
