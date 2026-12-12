# C3 — Post-Freeze Static Moderator Analysis

**Label:** `EXPLORATORY / POST-CONFIRMATORY`

**Population:** all 120 applicable formal tasks (40 set_effect, 40 rename_entity, 40 migrate_signature). No task was removed because it is a ceiling/floor case.

**Freeze:** features come from `E5-STATIC-TASK-FEATURES.csv` (SHA-256 `4ae7323b...`), produced by `static_feature_extractor.py` (SHA-256 `96c25563...`) under `STATIC-FEATURE-SPEC.md` (SHA-256 `4f214110...`); `STATIC-FEATURE-FREEZE.json` records `NO E5 OUTCOME SOURCE WAS READ BY FEATURE EXTRACTION`. The outcome join (this file) happened only after that freeze.

**Outcome:** `d(t) = S_HYBRID(t) − S_TEXT(t)` from the frozen final result index.

## Family summary

| Family | n | mean d | win / tie / loss |
| --- | ---: | ---: | ---: |
| set_effect | 40 | −0.0000 | 5 / 30 / 5 |
| rename_entity | 40 | 0.0000 | 0 / 40 / 0 |
| migrate_signature | 40 | +0.0583 | 13 / 18 / 9 |

The only family with a nonzero mean is migrate_signature, whose semantic affordance was found in C0 to be **systematically non-functional** (60/60 canonical invocations rejected; `SYSTEMATIC_EXECUTOR_DEFECT`).

## Radius associations (Spearman)

| Feature | ρ (all 120) | ρ within family | ρ between family (n=3) |
| --- | ---: | ---: | ---: |
| changed_defs | 0.064 | 0.048 | 0.500 |
| call_sites_changed_entity | 0.098 | 0.111 | 0.505 |
| refs_changed_entity | 0.096 | 0.094 | 0.503 |
| reference_diff_lines | 0.074 | 0.094 | 0.332 |
| changed_source_lines | 0.083 | 0.094 | 0.311 |
| semantic_sites_changed | 0.096 | 0.094 | 0.504 |
| changed_line_span | 0.049 | 0.094 | 0.071 |
| max_propagation_depth | 0.049 | (no variance) | 0.500 |

Pooled correlations are weak and non-significant (p > 0.28 in every case). Within-family correlations are also weak (≤ 0.11). Between-family correlations are driven entirely by the single nonzero family (migrate) and are confounded with family identity and tool reliability; with only three families they carry no inferential weight.

## Coverage and burden associations

| Feature | ρ (all 120) | ρ within family |
| --- | ---: | ---: |
| affordance_coverage_fraction | −0.039 | −0.048 |
| obligations_requiring_extra_text | +0.039 | +0.048 |
| obligations_load_bearing | +0.039 | +0.048 |
| obligations_state_transition | −0.049 | (no variance) |
| obligations_state_entry | −0.033 | 0.000 |

No coverage or burden feature shows a meaningful association with d(t), inside or across families.

## Family-adjusted models (d ~ family dummies + feature)

| Feature | β | SE | t | p (normal approx) |
| --- | ---: | ---: | ---: | ---: |
| reference_diff_lines | 0.01145 | 0.00605 | 1.893 | 0.058 |
| changed_defs | 0.05000 | 0.04194 | 1.192 | 0.233 |
| call_sites_changed_entity | 0.03534 | 0.01658 | 2.131 | 0.033 |
| affordance_coverage_fraction | −0.29940 | 0.25116 | −1.192 | 0.233 |
| obligations_load_bearing | 0.05000 | 0.04194 | 1.192 | 0.233 |

The only family-adjusted term below 0.05 is call-site count, and it does not survive the sensitivity set (see below); it is reported as an exploratory trend at most.

## Sensitivities (all labeled; none replaces the all-120 main analysis)

| Sensitivity | n | mean d | ρ(diff_lines) | ρ(call_sites) | ρ(coverage) |
| --- | ---: | ---: | ---: | ---: | ---: |
| main (all 120) | 120 | +0.0194 | 0.074 | 0.098 | −0.039 |
| exclude correctness ceiling (both arms 3/3: all 40 rename + 12 set_effect) | 68 | +0.0343 | 0.142 | 0.151 | −0.044 |
| exclude set_effect hard floor (21 tasks) | 99 | +0.0236 | 0.071 | 0.102 | −0.062 |
| exclude C152/C153 | 118 | +0.0028 | 0.033 | 0.050 | −0.002 |
| exclude migrate (tool mechanically unavailable) | 80 | −0.0000 | 0.000 | 0.000 | 0.000 |

After removing the migrate family — the only family with a clearly nonzero mean d and the family whose affordance C0 showed to be broken — static radius and coverage associations collapse to ~0 (set_effect retains a symmetric 5/5 win/loss pattern and rename is at the ceiling; neither produces a radius gradient). Excluding C152/C153 also reduces the pooled signal to near zero. The call-site trend in the family-adjusted model is therefore not robust.

## Interpretation

1. Static radius does **not** robustly explain TEXT–HYBRID heterogeneity in this pool. Any pooled correlation is carried by the migrate family, which is exactly the family whose treatment is degraded.
2. Affordance coverage does **not** explain more than family labels. Coverage fraction and obligation burden show no within-family signal.
3. The heterogeneity that exists (migrate +0.0583, collapsing to +0.0088 when C152/C153 are removed) is attributable to two influential outcome cases in a family whose semantic tool was non-functional; it cannot be credited to radius or to the affordance.
4. No composite semantic-radius score is defined or justified by these results.
