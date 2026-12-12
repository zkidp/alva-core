# Dataset A Gold Freeze

```text
authorization                 : DATASET_A_SEMANTIC_GOLD_ADJUDICATION_AUTHORIZED
status                        : DATASET_A_GOLD_FROZEN / AWAITING PROTOCOL-OWNER REVIEW
workloads                     : 90 / 90
final classes                 : A=26 B=57 C=7 D=0
valid semantic obligations    : 102
pre-resolution class agreement: 78/90 (0.866667)
pre-resolution Cohen's kappa  : 0.736585
model experiment outputs used : NO
model stage                   : NOT AUTHORIZED
```

## Frozen adjudication chain

```text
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
```

## Frozen final artifacts

`FINAL-GOLD-HASHES.sha256` pins each of the 90 individual per-workload
records.

```text
final/FINAL-GOLD-HASHES.sha256
  19c534f7b6cb348ae4958329989c71dac1ddde35de5c1857c16d22d02e961ddc
final/FINAL-GOLD-MANIFEST.json
  1957f9e0437e822dfb93b8f9a98b1dec2ee8dff179d38c35120dd158dc7838aa
final/GOLD-AGGREGATE.json
  a357d9de38bf9868c3de7761e9c61f4abee88ffecd76e30520550649e5754d28
final/GOLD-AGGREGATE.md
  02b634be6e14f00d14ce3d9dc4e0ee24ee41a74937d44c7e38c37871ee8f6266
final/GOLD-AUDIT.json
  a06176b093492e4f6dd802f36410c9e1f7f51445102aa9dac025e78d989c0062
final/GOLD-AUDIT.md
  fad6faadc459b63bf54d6bd495d4e36acdba355359135f58ba8a80f27de1c91b
tools/finalize_gold.py
  90569c6c8354fc47a09904526c579c9a0abbe041ecbf080cdde9512c743fb3e1
tools/verify_final_gold.py
  0fdeb841fb0e127e6cb5c061763ab9c0a7b5e64c83ae18facf0fceb88254549c
```

The offline verifier passed 90/90 record hashes, input/resolution identity and
order, final classes, semantic fields, nine domain quotas, aggregate counts,
and the model-blind audit boundary.  Gold construction stops at this freeze.
No model manifest, prompt registry, analysis plan, or model run is authorized
by this record.
