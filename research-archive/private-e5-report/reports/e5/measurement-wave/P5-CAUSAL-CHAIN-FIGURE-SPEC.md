# P5 — Candidate Causal-Chain Figure Specification

Directed chain (left to right), one lane per family:

```mermaid
flowchart LR
  subgraph rename_entity
    R1[Tool exposure] --> R2[Attempt 120/120] --> R3[Acceptance 180 ok/0 rej]
    R3 --> R4[Intended transition delivered] --> R5[Coverage complete]
    R5 --> R6[Covered obligation satisfied] --> R7[E2E ceiling 120/120]
    R7 --> R8[Efficiency: lower paired burden]
  end
  subgraph set_effect
    S1[Tool exposure] --> S2[Attempt 81/120] --> S3[Acceptance 81 ok/0 rej]
    S3 --> S4[Intended transition delivered when adopted] --> S5[Coverage partial: OBL-001 only]
    S5 --> S6[Covered obligation high; OBL-002 bottleneck] --> S7[E2E no advantage (d=0)]
    S7 --> S8[Efficiency: no clear advantage]
  end
  subgraph migrate_signature
    M1[Tool exposure] --> M2[Attempt 120/120] --> M3[Acceptance 6 ok/329 rejected]
    M3 --> M4[Intended transition NOT delivered] -.-> M5[Coverage unrealized]
    M5 -.-> M6[No covered-obligation signal] -.-> M7[Family d=+0.0583 uninterpretable]
    M7 -.-> M8[Efficiency: higher cost]
  end
```

Figure caption: each link is evidenced (P0-P3); dashed links denote treatment-fidelity failure.
Semantics: family rows must not be collapsed into one ratio; reliability, coverage/alignment, coverage moderation, and end-to-end outcome are separate nodes.
