# C5 — E5 Mechanism Boundary Decision

**Label:** `EXPLORATORY / POST-CONFIRMATORY`

**Record:** `E5_MECHANISM_BOUNDARY_DECISION_01`

This memo integrates C0 (migrate treatment fidelity), C1 (set_effect floor audit), C2 (frozen static feature set), C3 (moderator analysis), and C4 (four focused checks). E5 confirmatory conclusions are untouched: H1 = FAIL, BREADTH = FAIL, neutral safety = PASS, E6 eligibility = FAIL.

## Answers to the eight decision questions

### 1. Is the set_effect hard floor a valid task phenomenon or a concrete evaluation defect?

Split answer. **C001 is a concrete verifier defect**: its operative verifier pins ALVA to a nonexistent host path, so all nine C001 formal sessions were unevaluable (3 TEXT + 3 HYBRID + 3 TV; C001 is a frozen TV32 member). **C028–C051 are construct-valid hard tasks**: operative references pass, wrong variants fail as targeted (recorded `F/P/P`, `P/F/P`), and the floor reflects a systematic model near-miss on the constructor/state-entry boolean requirement (OBL-002), not an artifact defect. A secondary verifier-quality issue (path-string oracle fallback when no binary is produced) is documented but does not explain the floor.

### 2. Was migrate_signature meaningfully delivered as an executable semantic affordance?

**No.** C0 reproduced canonical reference-derived invocations for all 40 tasks through the frozen executor: 60/60 rejected with `could not add parameter to <fn>`; verdict `SYSTEMATIC_EXECUTOR_DEFECT`. The root cause is an executor layout assumption (`(params\n`) that no formal fixture satisfies.

### 3. Does semantic radius explain any observable TEXT–HYBRID heterogeneity?

**No robust evidence.** Within-family radius correlations are ≤ 0.11 and non-significant; pooled correlations are carried by the migrate family, whose treatment is degraded. After excluding migrate (mechanically unavailable), radius associations collapse to ~0. The semantic-radius hypothesis remains **untested in a functioning-migrate world**, but within the measurable E5 pool it does not explain heterogeneity.

### 4. Does affordance coverage explain more than family labels alone?

**No.** Coverage fraction and obligation-burden features show no within-family association with d(t) (ρ ≈ ±0.05 at most; family-adjusted β non-significant). Coverage differences are design properties of the strata (single vs mixed), not moderators of observed leverage.

### 5. Are C152/C153 structurally exceptional or merely influential stochastic cases?

**Influential outcome cases, not structurally unique.** They are the only two 0→3 tasks in migrate, and removing them drops the family Δ from +0.0583 to +0.0088. Their static values sit at the pool maximum for call sites/diff lines but are shared with other tasks (percentile ranks 50–65 on the frozen feature set). They are therefore statistically influential but not unique on static features.

### 6. Does rename_entity retain a robust paired efficiency advantage at correctness ceiling?

**Yes, descriptively.** 120/120 PASS in both arms; exact paired comparisons (same candidate, same replicate) favor HYBRID on 68.3% of token pairs, 74.2% of reasoning-token pairs, 63.3% of turn/tool pairs, 61.7% of check pairs, and 100% of text-write pairs (median paired token saving ≈ 10.8k; median −2 turns, −1 write). No causal generalization beyond this ceiling-level pool.

### 7. Does TV32 support a hypothesis that semantic observation deserves separate low-cost evaluation?

**Only in the weak sense permitted.** On the frozen TV32, TV and HYBRID both scored 80/96 while TEXT scored 77/96. TV is not low-cost: median tokens 70.0k vs 58.7k (HYBRID) and 58.0k (TEXT); median turns 24 vs 21. The permitted hypothesis (low-cost semantic observation may capture useful structural information without mutation) is **not** supported as stated because the current TV implementation is expensive; the observation that TV matched HYBRID without mutation tools is worth noting but does not license an architectural conclusion.

### 8. What evidence-bounded architectural claim survives E5?

**`INTERFACE_RELIABILITY_DOMINATES`** as an internal decision label, with the boundary stated in paper language below (and `INSUFFICIENT_EVIDENCE` for any static-radius moderation claim as a secondary boundary):

- rename_entity: functional affordance, 100% adoption, 0 rejections → robust efficiency gain at the correctness ceiling;
- set_effect: functional but partial-coverage affordance → no session-level correctness gain; adopted/non-adopted association exists only outside the hard floor;
- migrate_signature: non-functional affordance (systematic executor defect) → the only family with a positive mean d, which therefore cannot be attributed to the affordance;
- TV observation tools: no correctness advantage over HYBRID and higher cost.

Observed TEXT–HYBRID heterogeneity is better described by **whether the semantic interface worked** than by structural radius. No static radius or coverage moderator survives family adjustment and sensitivity analysis; radius moderation is untestable in the one nonzero family until the migrate executor is repaired under a new protocol.

Paper-appropriate wording (D0 reconciliation): treatment fidelity, rather than static semantic radius, was the primary limitation on interpreting family-level heterogeneity; interface reliability emerged as the dominant **interpretive boundary**, not a proven mechanism (there was no randomized manipulation of reliability). Coverage is a useful construct description for set_effect (the affordance serves OBL-001 only, 1/3 coverage on mixed floor tasks), but coverage **moderation** is not supported. These three claims must not be collapsed into one.

## STOP

Per protocol, this is the end of C-stage. No model session, no routed HYBRID, no dynamic exposure, no E6, no tool repair, and no new experiment was launched. The complete evidence package is `E5-C-STAGE-EVIDENCE-PACKAGE.json`.
