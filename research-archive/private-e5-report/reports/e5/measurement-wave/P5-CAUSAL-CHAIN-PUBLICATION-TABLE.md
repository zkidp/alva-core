# P5 — Causal-Chain Synthesis (publication table)

| Family | Exposure | Attempt | Executor acceptance | Intended transition | Coverage | Covered-obl. satisfaction | End-to-end | Efficiency |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| rename_entity | yes | 120/120 HYBRID sessions | 180 ok / 0 rejected | yes (verified rename, 0 rejects) | complete for mutation work; preservation obligation unchanged | high (ceiling PASS both arms) | TEXT 120/120, HYBRID 120/120 (d=0) | HYBRID lower: median tokens -10,799 paired; -2 turns; -1 write |
| set_effect | yes | 81/120 HYBRID sessions | 81 ok / 0 rejected | yes when adopted | partial: serves OBL-001 only (1/3 on mixed floor tasks) | high on covered obligation; OBL-002 bottleneck in both arms | TEXT 47/120, HYBRID 47/120 (d=0) | no clear advantage (HYBRID median tokens 66.4k vs TEXT 62.9k) |
| migrate_signature | yes | 120/120 HYBRID sessions | 6 ok / 329 rejected (canonical C0: 0/60) | not delivered (SYSTEMATIC_EXECUTOR_DEFECT) | intended but unrealized | not assessable via affordance | family d=+0.0583, not attributable to affordance | HYBRID costlier (median tokens 87.5k vs 67.9k) |

Boundary: the matrix preserves reliability (executor acceptance), coverage/alignment (obligation coverage), coverage moderation (not supported; P3), and end-to-end outcome as separate dimensions. No single Delta_covered/Delta_full ratio is imposed across families.
