# Dataset A Gold Construction Start Freeze

```text
authorization : DATASET_A_SEMANTIC_GOLD_ADJUDICATION_AUTHORIZED
date          : 2026-08-24
workloads     : 90 frozen selected workloads
hash/identity gate : PASS 90/90
```

## Frozen inputs and instructions

```text
72ae016a8b33865cfe0da1d332649361cc5fdb64fd036b321d55c49768c73aa3  GOLD-INPUT-MANIFEST.json
7aeac5b6d511f1f9df2107808bf5779402d3e7f0151c3e8e7a1cbda66084849e  GOLD-ADJUDICATION-INSTRUCTIONS.md
51d03ab434842e00ba8cbdc559f7126be5b610ae245e93c026507da09bdbea8e  GOLD-RECORD-SCHEMA.json
776fec63598a23d3b038732ab843b8b52bff52a77cef7ad371e659c15206facf  tools/prepare_gold_inputs.py
```

Both initial adjudicators receive the same frozen input and instructions. Each
must submit a complete 90-record initial adjudication without reading the
other's work. Initial records will be hash-frozen before disagreement analysis
or third adjudication.

## Stage boundary

```text
Dataset A semantic reading / gold adjudication : AUTHORIZED
evaluated model assistance / model runs         : NOT AUTHORIZED
Dataset B seed acquisition                      : NOT AUTHORIZED
compiler / checker / core / capability work     : NOT AUTHORIZED
```
