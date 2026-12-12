# Dataset A Pre-Resolution Initial Records Freeze

```text
status            : TWO_INDEPENDENT_INITIAL_RECORDS_FROZEN
date              : 2026-08-24
workloads each    : 90/90
comparison run    : NOT YET PERFORMED AT FREEZE
third resolution  : NOT YET PERFORMED AT FREEZE
```

Both adjudicators used the same frozen input/instructions, attested
independence, consulted no supporting bytes, and consulted no experiment model
outputs. Both records passed identity, title/body hash, exact evidence-span,
obligation/gate alignment, and A/B/C/D total-function validation.

## Frozen initial records

```text
4711cbf6cdc8ac9ce1aa0d160af6e60b9fe8d2f09c53945b7c4ef6bc7022ae77  adjudicator-1/INITIAL-ADJUDICATION.json
3634b6ce007306fef10054d63341bcb76ef6590892bdacc781d40b5bca6f5763  adjudicator-1/SUBMISSION.md
87c53841153c4948451795f6864ee24cd26ff8f21f35548edbae0714e365db44  adjudicator-2/INITIAL-ADJUDICATION.json
ea7da6ec84810252bfbd061b20105b2aa6f7d71e36755a4361d39cca344a4d6d  adjudicator-2/SUBMISSION.md
```

```text
adjudicator 1 counts : A=26 B=60 C=4 D=0
adjudicator 2 counts : A=28 B=54 C=8 D=0
```

## Frozen validation/comparison tooling

```text
d5d61bfd9796d07b594e4b5dccf5898cdd38a2187bbe8f6b8f66039f0382e8fb  tools/validate_initial_adjudication.py
c0016e7f7b93ea7d34e8f712fe86b48e6759d83f59a4fc5b1caa233f6949763e  tools/compare_initial_adjudications.py
```

The two initial JSON files are immutable from this point. Disagreement analysis
and resolution must reference these hashes and must never overwrite them.

## Stage boundary

```text
pre-resolution comparison / disagreement extraction : NEXT AUTHORIZED STEP
third adjudication                                   : ONLY AFTER comparison
Dataset A model evaluation                           : NOT AUTHORIZED
Dataset B seed acquisition                           : NOT AUTHORIZED
compiler / core / capability work                    : NOT AUTHORIZED
```
