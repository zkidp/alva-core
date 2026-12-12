# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — Dataset B Protocol Freeze

```text
status              : DATASET_B_PROTOCOL_FROZEN
authorization       : DATASET-B-PROTOCOL_FREEZE_AUTHORIZED
authorization basis : 6dd89551e4262ad5b20f6adf42af1326ccd185bd (reviewed
                      Dataset B final increment)
date                : 2026-08-25
branch              : codex/evidence-gated-task-sufficiency-00
freeze commit       : this commit
```

## Byte-identical protocol promotion

`DATASET-B-PROTOCOL-DRAFT.md` was promoted to `DATASET-B-PROTOCOL.md` by a
byte-identical rename (commit 77beb0e). No semantic or byte change was
made.

```text
source path before freeze : DATASET-B-PROTOCOL-DRAFT.md
frozen protocol path      : DATASET-B-PROTOCOL.md
pre-rename SHA-256        : FA62CDA9D985005AEC0045FFB02DB8AD1987607982CA11F8810E68ED7DAE1A36
post-rename SHA-256       : FA62CDA9D985005AEC0045FFB02DB8AD1987607982CA11F8810E68ED7DAE1A36
byte identity             : PASS
```

## Binding of historical draft labels

```text
All mechanics and values contained in the reviewed DATASET-B-PROTOCOL.md,
including sections carrying historical "(candidate)" draft labels, are
adopted as binding by this freeze.

Those labels are lifecycle residue only and do not denote unbound
parameters after this freeze.
```

## Frozen evidence identities

```text
DATASET-B-PROTOCOL.md SHA-256
  FA62CDA9D985005AEC0045FFB02DB8AD1987607982CA11F8810E68ED7DAE1A36

dataset-b/SOURCE-UNIVERSE-AUDIT.md SHA-256 (committed bytes)
  0004B844C100B38AB7A016572792B5E08EEABC005D0C8ADBC85546B8E29B4020

dataset-b/SOURCE-UNIVERSE-RAW.json SHA-256 (committed bytes)
  DEE76FCA2F69AE0423C2271A4DB235350DD4DC8A7A3BAF3830A37BEC10CC5D63
```

```text
Line-ending note for SOURCE-UNIVERSE-RAW.json:
  DATASET-B-PROTOCOL.md's "Additional frozen-boundary items" section lists
  a pre-commit working-tree hash (1E01B71795CD86FADC5D57462859956D7EF6DAAC
  057DADF25FFB84C40A690121) computed on the Windows working tree (CRLF).
  The authoritative committed-bytes hash is DEE76FCA2F69AE0423C2271A4DB23
  5350DD4DC8A7A3BAF3830A37BEC10CC5D63. The file content is identical
  modulo line endings; this is the same checkout/line-ending class of
  artifact previously noted for the Dataset A gold verifier.
```

## Dataset A identity / disjointness base (provenance pin)

```text
exact file : evidence-gated-task-sufficiency-00/SOURCE-IDENTITY-AUDIT.json
exact commit : af6613da18698b939d0ee2969df82083d189ed71
SHA-256 (committed bytes) : BE35D2A911FE59E8963E7347ADE0F0C9357992079E087D9A98CC28E287E3AACD

This file supplies both the frozen Dataset A repository IDs and the prior
evidence repository IDs used by the Dataset B identity audit.

Note (housekeeping, does not block this freeze): the Dataset A protocol
freeze record lists a different SHA-256 for this file
(5292B0368E86AB79C96AE383628B15C3691A61734D4120201656E190A81BE184) and for
DATASET-A-PROTOCOL.md / SOURCE-IDENTITY-AUDIT.md. None of those three
recorded values matches any committed blob at bfc9a1b..af6613d (the
byte-identical promotion itself is independently verified:
DATASET-A-PROTOCOL-DRAFT.md blob == DATASET-A-PROTOCOL.md blob ==
CDD262779AB33989E970BB806882B8923C679D876468E676EEC57BEB89876BE0). The
frozen A record's hash list appears to have been computed on a working-tree
state and is recommended for reconciliation via an additive erratum.
```

## Frozen Dataset B facts

```text
exact seed n            : 36 (9 domains x 4 valid seed triplets/domain)
challenge instances     : 36 x 3 = 108 (A=36, B=36, C=36)
source universe         : 216 repositories = 9 domains x 24, fixed order
identity authority      : github_repository_id (numeric)
audit result            : 216/216 resolved; 216 unique IDs; 0 duplicates;
                          B ∩ Dataset A IDs = EMPTY; B ∩ prior IDs = EMPTY;
                          unresolved-token guard = PASS; 9 redirects recorded
selection               : first 4 valid triplets per domain in frozen order
quota-failure terminal  : HOLD_CHALLENGE_SEED_QUOTA_UNSATISFIABLE
```

## Stage boundary after this freeze

Authorized (strictly limited to the frozen 216-repository universe and the
frozen total function):

```text
Dataset B issue enumeration      : AUTHORIZED
Dataset B mechanical acquisition : AUTHORIZED
Dataset B seed transformability  : AUTHORIZED
Dataset B A/B/C construction     : AUTHORIZED
Dataset B gold adjudication      : AUTHORIZED
```

Still NOT authorized:

```text
Universe expansion             : NOT AUTHORIZED
Transformation-rule relaxation : NOT AUTHORIZED
Post-hoc seed substitution     : NOT AUTHORIZED
MODEL-MANIFEST stage           : NOT AUTHORIZED
PROMPT-REGISTRY                : NOT AUTHORIZED
ANALYSIS-PLAN                  : NOT AUTHORIZED
Model runs                     : NOT AUTHORIZED
Semantic capability/core work  : NOT AUTHORIZED
```

```text
If any domain yields fewer than 4 valid triplets, stop at the pre-locked
terminal HOLD_CHALLENGE_SEED_QUOTA_UNSATISFIABLE. No repository beyond the
frozen 24/domain frame may be added, and no transformation rule may be
relaxed, regardless of work already performed.
```
