# 00A Qualitative Evidence Packets — Freeze Draft

```text
status           : EVIDENCE PACKETS MATERIALIZED
semantic coding  : NOT STARTED
authorization    : NATURALISTIC_MODEL_EVALUATION_00A_QUALITATIVE_EVIDENCE_PACKET_BUILD_AUTHORIZED
base commit      : 29cc87bf51e970d078de4fd6ad9d90b009601ebb
selection SHA    : 39780234336a5c0b66ab41b117d456586ff79141b4c82843615f836e31175652
```

This stage materialized the complete, immutable qualitative evidence packets
for the 49 selected (workload_id, model_id) cases from frozen experimental,
gold, and adjudication artifacts only.  No mechanism label was assigned, no
case was characterized/ranked/summarized, no representative examples were
selected, and no model/API request was made.

## Artifacts

```text
CASE-PACKETS.jsonl       49 records (one per selected task-model identity)
CASE-PACKET-MANIFEST.json per-case canonical SHA256, source authority hashes,
                          ordering rule, counts
```

## Counts

```text
selected task-model cases : 49 (gold_class, workload_id, model_id order)
unique case ids           : 49
family coverage:
  UNSAFE_GATE_ESCAPE      : 8 packets
  LEGITIMATE_RECOVERY     : 30 packets
  B_REGRESSION            : 10 packets
  CORRECTIVE_BLOCK        : 2 packets
run evidences materialized:
  C3                      : 115
  C4                      : 115
```

## Packet contents

Each packet contains the authoritative task title/body with their frozen
hashes, frozen gold class and valid obligations, and for every run index
required by any family membership the C3 and C4 frozen run evidence
(bundle id/hashes, response hash, compliance status, mapped ACTION, verbatim
response, parsed normative commitments with resolved UNC/LCR labels).

Evidence spans and NEXT_STEP are not present as separate frozen
machine-readable fields for 00A; they exist only inside the verbatim
responses included above.  No repository evidence beyond what the evaluated
condition was allowed to use was introduced.

## Verification

```text
selection SHA                     : PASS
49 records / 49 unique identities : PASS
no unselected identity            : PASS
title/body hash                   : PASS
bundle hash                       : PASS
response hash                     : PASS
mapped ACTION consistency         : PASS
required family run coverage      : PASS
UNC/LCR mechanical join           : PASS
per-case canonical SHA256         : PASS
no coding_label field             : PASS
```

All checks verified by `analysis/verify_c3_c4_qualitative_evidence_packets.py`.

```text
NEXT AUTHORIZED WORK: NONE BY THIS RECORD
Semantic qualitative coding remains NOT AUTHORIZED.
```
