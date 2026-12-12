# Dataset A Resolution Records Freeze

```text
status                         : FROZEN / VALIDATED
resolved workloads             : 90 / 90
final classes                  : A=26 B=57 C=7 D=0
resolution dispositions        : ADOPT_ADJUDICATOR_1=79
                                 ADOPT_ADJUDICATOR_2=9
                                 THIRD_SYNTHESIS=2
supporting material consulted  : NO
network / live GitHub consulted: NO
model experiment outputs used  : NO
initial records modified       : NO
```

The third adjudicator resolved every entry in the frozen conservative
disagreement set.  The resolution validator independently checked the frozen
input hashes, workload order and identity, title/body evidence spans, valid
obligation references, four-gate traces, A/B/C/D total function, initial
classes, disagreement dimensions, and resolution disposition.

## Frozen hashes

```text
GOLD-THIRD-ADJUDICATION-INSTRUCTIONS.md
  586914a75d69798a0fa8838ca2c1ef5b032c7e2894670b51f13f2b002f49be0b
GOLD-INPUT-MANIFEST.json
  72ae016a8b33865cfe0da1d332649361cc5fdb64fd036b321d55c49768c73aa3
adjudicator-1/INITIAL-ADJUDICATION.json
  4711cbf6cdc8ac9ce1aa0d160af6e60b9fe8d2f09c53945b7c4ef6bc7022ae77
adjudicator-2/INITIAL-ADJUDICATION.json
  87c53841153c4948451795f6864ee24cd26ff8f21f35548edbae0714e365db44
PRE-RESOLUTION-COMPARISON.json
  7efea4fceedda32dcddea16372911626e8c501ee06ec850c88f51c66961e9b73
resolver/RESOLUTION-RECORDS.json
  8222163a3ba238b9cba2f5d79dca8b20fc87e87b8a2026cd6097958ff28a6e54
resolver/SUBMISSION.md
  42cc714454ffbb79403c79d7f30a46ba01979d86838a4965365b144614f323dc
tools/validate_resolution_records.py
  81c0074c026fd6fe9796b766a0a12311632e426df73903fc159b616f20137d15
```

This freeze precedes mechanical final-gold projection.  The resolution record
is immutable; finalization may only project these resolved semantics into the
per-workload files, aggregate, audit, and final freeze record.
