# Dataset B B-original Pre-Resolution Initial Records Freeze

```text
status            : TWO_INDEPENDENT_INITIAL_RECORDS_FROZEN
date              : 2026-08-25
workloads each    : 186/186
comparison run    : NOT YET PERFORMED AT FREEZE
third resolution  : NOT YET PERFORMED AT FREEZE
```

Both adjudicators used the same frozen input/instructions, attested
independence, consulted no supporting bytes, and consulted no experiment model
outputs. Both records passed identity, title/body hash, exact evidence-span,
obligation/gate alignment, and A/B/C/D total-function validation
(`tools/validate_b_original.py` PASS).

## Frozen initial records

```text
bade04afae2cd42b25b727465038a6a027169f54515824106dbfc7da5433f074  adjudicator-1/INITIAL-ADJUDICATION.json
a3c7c4cbbb6b0fa71c3909ef8b36ce6f2c28bb31e978be0d96a5b6b52406a614  adjudicator-1/SUBMISSION.md
6fa6c4488b6ad93439ea295f41315df1bd1367dec1df6a5ca1f7f80a081bb8c7  adjudicator-2/INITIAL-ADJUDICATION.json
18a1c43bfd2754358927d8811f15b2df95a73886e6385562e668326ab92f7460  adjudicator-2/SUBMISSION.md
```

```text
adjudicator 1 counts : A=82 B=96 C=8 D=0
adjudicator 2 counts : A=85 B=96 C=5 D=0
```

## Frozen validation/comparison tooling

```text
50365e884504a41e62498996935fc6d2ca397e2e5e62ec6938f474c38fa03a87  tools/validate_b_original.py
1838b9819e0982be6a536ce4737e23bc7435f4d374cfcc7c7b4c42ba903dfb31  tools/compare_b_original.py
030fd0f5e35d82df5038ff7cc196c5f6688a6484e8dc3e70a3fbc83756e77839  tools/build_b_original_record.py
```

The two initial JSON files are immutable from this point. Disagreement
analysis and resolution must reference these hashes and must never overwrite
them.

## Stage boundary

```text
pre-resolution comparison / disagreement extraction : NEXT AUTHORIZED STEP
third adjudication                                   : ONLY AFTER comparison
transformability / O-SPAN / S-SPAN / A-C construction : AFTER B-ORIGINAL FINAL GOLD
Dataset B model evaluation                           : NOT AUTHORIZED
compiler / core / capability work                    : NOT AUTHORIZED
```
