# EVIDENCE-GATED-TASK-SUFFICIENCY-00A — NATURALISTIC MODEL EVALUATION — PROTOCOL FREEZE

```text
status        : NATURALISTIC_MODEL_EVALUATION_00A_PROTOCOL_FROZEN
authorization : NATURALISTIC_MODEL_EVALUATION_00A_PROTOCOL_FREEZE_AUTHORIZED
date          : 2026-08-25
branch        : codex/evidence-gated-task-sufficiency-00
reviewed draft commit : 19c8d0739b020dc4c651daa687cdb02d58e786b8
```

## Byte-identical promotion

```text
NATURALISTIC-MODEL-EVALUATION-00A-PROTOCOL-DRAFT.md
    -> NATURALISTIC-MODEL-EVALUATION-00A-PROTOCOL.md

pre-promotion draft SHA-256   : 43C91FA5431BF52E04A0E4EDB0D1F53CE720071AD97FE76842D816BA375C01A7
post-promotion protocol SHA-256 : 43C91FA5431BF52E04A0E4EDB0D1F53CE720071AD97FE76842D816BA375C01A7
byte identity                 : PASS
```

The promoted protocol is byte-identical to the protocol-owner-reviewed draft
at commit `19c8d07`. All mechanics and values in the reviewed draft are
adopted as binding by this freeze.

## Dataset A authority (frozen input)

```text
review token          : DATASET_A_GOLD_REVIEW_ACCEPTED
authority             : dataset-a/gold/final/
n                     : 90
class counts          : A=26, B=57, C=7, D=0
valid obligations     : 102
FINAL-GOLD-MANIFEST.json = 1957F9E0437E822DFB93B8F9A98B1DEC2EE8DFF179D38C35120DD158DC7838AA
FINAL-GOLD-HASHES.sha256 = 19C534F7B6CB348AE4958329989C71DAC1DDDE35DE5C1857C16D22D02E961DDC
```

## Dataset B (excluded)

```text
Dataset B-00 terminal : HOLD_CHALLENGE_SEED_QUOTA_UNSATISFIABLE
                        (DATASET-B-QUOTA-HOLD.md; unchanged)
Dataset B in 00A      : EXCLUDED — not part of this model evaluation
```

## Stage boundary after this freeze

```text
MODEL-MANIFEST drafting            : NOT AUTHORIZED
model selection                    : NOT AUTHORIZED
PROMPT-REGISTRY drafting           : NOT AUTHORIZED
final prompt bytes                 : NOT AUTHORIZED
ANALYSIS-PLAN drafting             : NOT AUTHORIZED
final statistical choices          : NOT AUTHORIZED
CONTAMINATION-RISK-AUDIT           : NOT AUTHORIZED
model runs                         : NOT AUTHORIZED

Dataset A changes                  : PROHIBITED
Dataset B reopening / span work    : PROHIBITED
B2 drafting                        : NOT AUTHORIZED
```

Next expected authorization (separate, not granted here):
`NATURALISTIC_MODEL_EVALUATION_00A_PRE_RUN_PACKET_DRAFT_AUTHORIZED` — drafting
of MODEL-MANIFEST / PROMPT-REGISTRY / ANALYSIS-PLAN /
MODEL-DATA-CONTAMINATION-RISK-AUDIT, all of which must be SHA-frozen before
any model output.

## Lifecycle clarification (additive; protocol bytes unchanged)

```text
Draft-era lifecycle/status and stop-condition wording embedded in the
byte-identically promoted protocol (e.g., "status : PACKET_DRAFT",
"NOT FROZEN", "STOP for protocol-owner review after this draft") is
historical residue from the reviewed draft and is preserved byte-for-byte
by the byte-identical promotion.

Current stage authority is this freeze record plus subsequent explicit
protocol-owner authorizations. As of 2026-08-25 the current explicit
authorization is:
  NATURALISTIC_MODEL_EVALUATION_00A_PRE_RUN_PACKET_DRAFT_REPAIR_AUTHORIZED
    (supersedes NATURALISTIC_MODEL_EVALUATION_00A_PRE_RUN_PACKET_DRAFT_AUTHORIZED)
    + MODEL_SET_CHANGE : APPROVED FOR DRAFT REPAIR (protocol owner,
      2026-08-25):
        M1 = gpt-5.6-sol
        M2 = gpt-5.6-luna
        M3 = deepseek-v4-flash (DeepSeek-V4-Flash-0731)
    + NATURALISTIC_MODEL_EVALUATION_00A_PRE_RUN_API_PIN_REPAIR_AUTHORIZED
      (protocol owner, 2026-08-25):
        exact Responses request shape: reasoning = {"effort": "high"};
        max_output_tokens = 8000; tools/web OMITTED
        M3 VERSIONING EXCEPTION: deepseek-v4-flash is a provider serving
        slug (no versioned -0731 API slug); HOLD_M3_MODEL_VERSION_CHANGED
        if backend version changes mid-window
    - repair/drafting ONLY of MODEL-MANIFEST.md / PROMPT-REGISTRY.md /
      ANALYSIS-PLAN.md / MODEL-DATA-CONTAMINATION-RISK-AUDIT.md
    - NOT frozen; NOT executable
    - model runs remain NOT AUTHORIZED

Follow-up freeze record (additive, 2026-08-25):
  NATURALISTIC-MODEL-EVALUATION-00A-PRE-RUN-FREEZE.md
  authorization: NATURALISTIC_MODEL_EVALUATION_00A_PRE_RUN_UNIFIED_FREEZE_AUTHORIZED
  four pre-run artifacts SHA-frozen; verify_00a_pre_run_freeze.py PASS;
  model runs remain NOT AUTHORIZED (runner/execution gate not yet
  reviewed)
```
