# P0 — rename_entity Efficiency Result Lock

**Label:** POST-CONFIRMATORY / EXPLORATORY (publication-ready artifact).

## Correctness

| Arm | PASS | Total |
| --- | ---: | ---: |
| TEXT | 120 | 120 |
| HYBRID | 120 | 120 |

## Semantic adoption (HYBRID)

- Sessions with >=1 ok `rename_entity` call: 120/120
- `rename_entity` ok calls: 180; rejected calls: 0

## Exact paired comparison (same candidate + replicate; HYBRID − TEXT)

| Metric | Median diff | Mean diff | Pairs favoring HYBRID |
| --- | ---: | ---: | ---: |
| tokens | -10799.0 | -9583.74 | 0.683 |
| reasoning | -319.5 | -405.58 | 0.742 |
| turns | -2.0 | -2.21 | 0.633 |
| tools | -2.0 | -2.21 | 0.633 |
| checks | -1.0 | -1.13 | 0.617 |
| writes | -1.0 | -1.0 | 1.0 |

Median paired total-token difference: **-10799.0** (HYBRID lower). Relative median token reduction vs TEXT median: **14.4%** (44631.5 vs 52159.5).

Median paired turn difference: -2.0; median paired text-write difference: -1.0.

## Interpretation boundary

This is evidence of **lower interaction burden on correctness-ceiling rename tasks with a functioning semantic route**, not evidence of general semantic superiority.

## Provenance

| Source | Path | SHA-256 |
| --- | --- | --- |
| Result index | `/srv/alva/evidence/e5-formal/E5-FORMAL-RESULT-INDEX.json` | `8d65809d4c5a6520d1b3b1f57946d9c91c432dc23b523823b9bbf476a55b7977` |
| Session manifest | `/srv/alva/repos/alva-research-private/exp5-selective-semantic-leverage/E5-FORMAL-SESSION-MANIFEST-1104-SUPERSEDING-01.json` | `1aebe3056dd0255805edf5a1084b6c40a99eff5089c6b518d639a76d6a88b66a` |
| Runtime binary | pinned alva | `eeb8d437c262fbfe1502141d26150fbfdecf15699eb521a4469b90ec7b8cca23` |

All 240 session evidence directories used are listed in `P0-RENAME-EFFICIENCY-RESULT.json` (evidence root `/srv/alva/evidence/e5-formal`).
