# ALLOWED-INPUT-MANIFEST pin-identity correction 01

> Date: 2026-09-01
> Status: **DRAFT FOR PROTOCOL-OWNER REVIEW**
> Trigger: provisioning audit flagged that the 8 repo-local
> `pinned_prospective_inputs` recorded in ALLOWED-INPUT-MANIFEST.json could
> not be reproduced from committed bytes in some audit attempts.
> Resolution: mechanical 8-file audit against the canonical manifest freeze
> commit; no scientific semantics, role permissions, forbidden inputs,
> G1-G8, I1-I8, candidate statements, affordance families, seed/selection,
> or thresholds are changed.

## 1. Canonical identity rule

```text
Canonical identity = Git blob bytes at commit
4714f0f7beed38a220cf4b18b2f9bec65101760f

For these text-only files, a CRLF checkout is an allowed transport
representation ONLY if CRLF -> LF normalization reproduces the canonical Git
blob byte-for-byte. Any other difference = mismatch / fail closed.
```

## 2. 8-file audit result (all LINE_ENDING_ONLY)

Audit run by `simulation/audit_manifest_pins.py` against canonical commit
`4714f0f7...` (the manifest freeze commit). For every pinned file, the
recorded manifest pin equals the CRLF representation of the canonical git
blob. No `STALE_PIN` was found.

| path | original_manifest_pin (lower) | canonical LF sha256 | canonical CRLF sha256 | class |
|---|---|---|---|---|
| E5-TASK-CONSTRUCTION-GOVERNANCE-FREEZE.md | 95fb1f17... | f43a8d9b... | 95fb1f17... | LINE_ENDING_ONLY |
| E5-TASK-CONSTRUCTION-GOVERNANCE-FREEZE-RECORD.json | 0879f2ce... | 77ded314... | 0879f2ce... | LINE_ENDING_ONLY |
| TASK-SLOT-MANIFEST.json | 3cb3dad7... | 28ca9492... | 3cb3dad7... | LINE_ENDING_ONLY |
| CANDIDATE-ID-MANIFEST.json | f40df092... | fee706bd... | f40df092... | LINE_ENDING_ONLY |
| DOMAIN-CATALOG.json | 8846df58... | a713749a... | 8846df58... | LINE_ENDING_ONLY |
| DOMAIN-POOL-MANIFEST.json | 3b1c4314... | f42371fe... | 3b1c4314... | LINE_ENDING_ONLY |
| TASK-STATEMENT-SCHEMA.json | 1f528d14... | d41ca55b... | 1f528d14... | LINE_ENDING_ONLY |
| GATE-CHECKER-SPEC.md | 3a2c59cc... | 8c738175... | 3a2c59cc... | LINE_ENDING_ONLY |

Independent confirmation: `E5-TASK-CONSTRUCTION-GOVERNANCE-FREEZE-RECORD.json`
exists in the repository history under exactly one blob (LF
`77ded314...` / CRLF `0879f2ce...`); the manifest pin `0879f2ce...` is its
CRLF representation. A protocol-owner audit reported LF `071592f3...` and
CRLF `f19d26ec...` for this file; those hashes do not exist for this file in
any repository commit (full-history blob scan: one unique blob only), and are
attributed to a local checkout/working-tree variant rather than committed
content.

## 3. Working-tree reconciliation (current checkout)

| path | working tree identity |
|---|---|
| E5-TASK-CONSTRUCTION-GOVERNANCE-FREEZE.md | LF blob exact |
| E5-TASK-CONSTRUCTION-GOVERNANCE-FREEZE-RECORD.json | CRLF representation (normalizes to blob) |
| TASK-SLOT-MANIFEST.json | LF blob exact |
| CANDIDATE-ID-MANIFEST.json | LF blob exact |
| DOMAIN-CATALOG.json | LF blob exact |
| DOMAIN-POOL-MANIFEST.json | LF blob exact |
| TASK-STATEMENT-SCHEMA.json | LF blob exact |
| GATE-CHECKER-SPEC.md | LF blob exact |

All 8 satisfy the canonical rule (blob exact or CRLF that normalizes to
blob). No content differs from the canonical blob.

## 4. C001 A/B/C provenance reconciliation

```text
AUTHOR_A actual provisioned inputs : all 8 canonical (or CRLF transport);
                                     TASK-STATEMENT.json authored from frozen
                                     A inputs; A-stage freeze binds
                                     27e363c3... (exact blob)
AUTHOR_B actual provisioned inputs : manifest b262758c..., 8 canonical inputs,
                                     pinned external inputs (binary eeb8d437...,
                                     HYBRID schema aae3a3f1..., guide
                                     eec946ff...); B-stage freeze binds
                                     artifact commit e2253cb
REVIEWER_C actual provisioned inputs: provisioning record 2259dee verified all
                                     8 canonical inputs + external inputs;
                                     supersession binds manifest b262758c...
```

No role is shown to have read a content-different version of any pinned file.
Therefore:

```text
C001 A provenance = PRESERVED
C001 B provenance = PRESERVED
C001 C provenance = PRESERVED
NO REPLAY REQUIRED
```

## 5. What is NOT changed

```text
allowed file set                 : UNCHANGED
A/B/C role permissions           : UNCHANGED
forbidden inputs                 : UNCHANGED
scientific semantics             : UNCHANGED
G1-G8 / I1-I8                    : UNCHANGED
candidate statements             : UNCHANGED
affordance families              : UNCHANGED
seed / selection / thresholds    : UNCHANGED
ALLOWED-INPUT-MANIFEST.json bytes: UNCHANGED (frozen; this is a correction
                                   overlay record, not an edit)
```

## 6. Stop boundaries

```text
correction 01                     : DRAFT (this record)
mechanical I1-I8                  : WAIT (after correction review)
C001 qualification                : NOT AUTHORIZED
C002-C216                         : PAUSED
seed / selection / model calls    : NOT AUTHORIZED
```
