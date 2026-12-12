# D0 — Post-Review Reporting Reconciliation

**Label:** `EXPLORATORY / POST-CONFIRMATORY`

**Record:** `E5_D0_RECONCILIATION_01`

**Independent review verdict being reconciled:** C-stage scientific analysis ACCEPTED with a narrow reporting/sensitivity gap: C001 belongs to the frozen TV32 as well as the primary TEXT/HYBRID sets, so the C001 verifier defect affects 9 formal sessions (3 TEXT + 3 HYBRID + 3 TV), not 6. No model rerun, no E5 change, and no H1 reopening is required.

## D0.1 — C001 corrective sensitivity

Machine numbers from the frozen result index (`E5-D0-C001-SENSITIVITY.json`):

| Contrast | Tasks | Mean task d(t) |
| --- | ---: | ---: |
| Primary TEXT/HYBRID (all 120 applicable) | 120 | **+0.01944** |
| Primary TEXT/HYBRID excluding C001 | 119 | **+0.01961** |
| set_effect family (all 40) | 40 | 0.0000 |
| set_effect family excluding C001 | 39 | 0.0000 |

Exact sign-flip p for the primary H1 contrast is unchanged by excluding C001 because C001 has d = 0 (removing it does not change the set of tasks with nonzero d). The frozen confirmatory p = 0.2163 is preserved; this is a sensitivity note, not a replacement primary result. H1 / BREADTH / E6 remain FAIL.

### TV32 — including and excluding defective C001

| Arm | PASS / total (incl C001) | PASS / total (excl C001) | Median tokens (excl) | Median turns (excl) | Median tools (excl) |
| --- | ---: | ---: | ---: | ---: | ---: |
| TEXT | 77/96 | **77/93** | 56,565 | 21.0 | 20.0 |
| HYBRID | 80/96 | **80/93** | 55,842 | 21.0 | 20.0 |
| TV | 80/96 | **80/93** | 66,196 | 23.0 | 22.0 |

Correctness ordering is unchanged (HYBRID = TV > TEXT); only the denominator changes. TV remains the most expensive arm even after excluding C001 (median tokens 66.2k vs 55.8–56.6k).

## D0.2 — Post-commit provenance attestation

`E5-C-STAGE-POST-COMMIT-ATTESTATION.json` binds the C-stage evidence package to commit `e9d351418abf87466c8f71f60a7ff74eff27b4b2` (parent `f6fe8f2d97f6a3a3aefc1948130ba31d65824728`, 32 added / 0 modified / 0 deleted, all under `reports/e5/`). The original `E5-C-STAGE-EVIDENCE-PACKAGE.json` is not modified.

## D0.3 — Downstream interpretation (reconciled)

- C001 is a concrete verifier defect (nonexistent ALVA path) affecting 9 formal sessions across TEXT/HYBRID/TV.
- `migrate_signature` was systematically non-functional in the frozen run (executor parameter-insertion defect); its family-level +5.83pp cannot be credited to the semantic affordance.
- Static semantic-radius moderation is not supported by E5; pooled signals collapse when the broken migrate family or C152/C153 is removed.
- The cleanest positive secondary result is the functioning `rename_entity` route: ceiling-level correctness (120/120 both arms) with reduced paired interaction burden (median paired token saving ≈ 10.8k; ~2 fewer turns; 1 fewer text write; 68–74% of pairs favor HYBRID).
- TV32 matched comparison holds under the C001-excluded sensitivity (HYBRID = TV > TEXT on correctness), and TV is not low-cost.

Wording boundary adopted for papers: interface reliability emerged as the dominant **interpretive boundary**; treatment fidelity, rather than static semantic radius, was the primary limitation on interpreting family-level heterogeneity. Distinguish:

- reliability = major treatment-fidelity boundary;
- coverage = useful construct description for set_effect (1/3 on the mixed floor tasks);
- coverage moderation = not supported by the moderator analysis.

Do not present "interface reliability dominates semantic leverage" as a proven mechanism; there was no randomized manipulation of reliability.

## D0.4 — STOP

This closes the E5 mechanism-analysis line. No further data mining, no model rerun, no migrate repair + replay, no E6, and no new ALVA arm experiment is launched. Remaining work (Paper 1 restructuring) is outside this protocol thread.
