# SPEC-AVAIL-00 — Recovery Provenance Record

```text
status            : RECOVERED_ARTIFACTS_GIT_VERIFIED
recovery_date     : 2026-08-23
repository        : zkidp/alva-research (private visibility)
branch            : codex/spec-avail-00
source            : recovered from byte-identical ChatGPT artifact copies
                     (SPEC-AVAIL-00-RECOVERY-PACK.zip)
zip_sha256        : 34B572AECDC96F79A80629438F8ECFBDAD31E65675B74333D1DDCBB50B28046C
git_verification  : VERIFIED (see below; the historical commits exist on this
                     branch and the recovered bytes match the git objects)
```

## Git verification (2026-08-23)

The branch `codex/spec-avail-00` on `zkidp/alva-research` contains the real
SPEC-AVAIL-00 history. Every recovered artifact that has a git counterpart
was checked byte-for-byte against the corresponding git object:

| recovered artifact | git object | SHA-256 | result |
|---|---|---|---|
| PROTOCOL.md | `b494d24:spec-avail-00/PROTOCOL.md` | `31B6A1B2…102932` | MATCH |
| PROTOCOL-FREEZE.md | `5cba338:spec-avail-00/PROTOCOL-FREEZE.md` | `45A323DC…3F5893` | MATCH (post-backfill version) |
| CODING-TAXONOMY.md | `372e779:spec-avail-00/CODING-TAXONOMY.md` | `B63EBF3C…8F0B82` | MATCH |
| WORKLOAD-SELECTION.md | `372e779:spec-avail-00/WORKLOAD-SELECTION.md` | `D19CC63B…A227A8A4` | MATCH |
| DIAGNOSTIC-GATES.md | `372e779:spec-avail-00/DIAGNOSTIC-GATES.md` | `E2258D25…C465374C` | MATCH |
| ERROR-EXCLUSION-BOUNDARY.md | `372e779:spec-avail-00/ERROR-EXCLUSION-BOUNDARY.md` | `2B9AE910…88E12767` | MATCH |
| CANDIDATE-MANIFEST.md | `13aec96:spec-avail-00/phase-a/CANDIDATE-MANIFEST.md` | `19F73CC1…B62867A68A` | MATCH |
| PHASE-A-SELECTION.md | `13aec96:spec-avail-00/phase-a/PHASE-A-SELECTION.md` | `8723B8C9…0F3F5893` | MATCH |
| PHASE-A-BUNDLE-HASH-ERRATUM.md | `1705436:spec-avail-00/phase-a/PHASE-A-BUNDLE-HASH-ERRATUM.md` | `BD096CDF…F5820E4` | MATCH |
| SEALED-BUNDLE-MANIFEST.md | `1705436:spec-avail-00/phase-a/SEALED-BUNDLE-MANIFEST.md` | `CC2F0556…A7161494` | MATCH |
| build_candidate_pool.py | no git object (recovery-pack only) | `99F9686C…E9BBC6C3` | recovery-pack verified |
| RECOVERY-NOTE.txt | recovery-pack only | `E8E8D8ED…1AE4D9A5` | recovery-pack verified |

Historical provenance labels are therefore now **verified Git objects** on
this branch:

```text
c4b116c seed
63836fd draft protocol packet
1ca6343 pre-freeze hardening
b494d24 final internal-consistency corrections
372e779 PROTOCOL-FREEZE (PHASE_A_AUTHORIZED; 5 authorized hashes; cd73ae8)
5cba338 record freeze_record_commit 372e779
13aec96 Phase A records (manifest, selection, selection audit, freeze)
2c01b4d record Phase A freeze_record_commit 13aec96
1705436 bundle-hash erratum -> HOLD_SPEC_AVAIL_PHASE_B_PROVENANCE
1b65112 handoff status doc
```

## Gap disclosure (resolved via git)

The recovery pack itself omitted WORKLOAD-SELECTION.md,
ERROR-EXCLUSION-BOUNDARY.md, SEED.md and BASELINE-QUESTIONS.md. All four are
present in git at `372e779` (spec-avail-00/) and their hashes match the
frozen values in PROTOCOL-FREEZE.md (D19CC63B…, 2B9AE910…); SEED.md and
BASELINE-QUESTIONS.md were verified as present in the tree. The only
artifact without a git counterpart is `build_candidate_pool.py`, whose
bytes are hash-verified from the recovery pack.

## Consequence for execution

Phase A v2 runs from this real commit. The metadata-only selection rule is
the frozen one in `spec-avail-00/WORKLOAD-SELECTION.md` (R1–R7, S1–S6) plus
the Phase-A execution instruction recorded in the v1 records (title-derived
domains; S4 title-only task completeness). The v1 Phase-A records and the
HOLD erratum are preserved unchanged.

## Non-claims

```text
no claim that v1 Phase-A bundles were ever sealed (erratum stands)
no claim that the v1 HOLD is lifted by this record
no protocol, compiler, checker, or gate change is made by this record
```
