# Paper 1 — Table Plan

**Record:** `E5_P9_TABLE_PLAN_01`. Main-text tables are numbered T1–T9; details and provenance tables move to an appendix. Every value appears verbatim in the frozen artifacts; no derived CI or imputed statistic is added.

| # | Table | Content (columns/rows) | Source | Status label |
| --- | --- | --- | --- | --- |
| T1 | Evidence trajectory before E5 | Study 1 / Study 2 / E4: question, design, result, implication (compressed rows) | Formal report Table 1 | Background (confirmatory where E4/E5 preregistered) |
| T2 | E5 design and frozen configuration | Formal tasks 168 (120+48); replicates 3; sessions 1104 (504/504/96); model/config/runtime/harness identity; schedule and manifest SHAs | Formal report Tables 2–3; §10–11 | CONFIRMATORY (frozen design) |
| T3 | Execution integrity | Scheduled 1104 = evaluated 1104 (1102 first attempt + 2 recovery); missing/identity/arm violation/duplicate/overwrite/fingerprint = 0; frozen-input modification = 0 | Formal report Table 5; integrity validator | CONFIRMATORY |
| T4 | Primary confirmatory result | TEXT/HYBRID mean task scores 0.6944/0.7139; Δ_app +0.0194; wins 18/88/14; exact sign-flip p 0.2163; weak-null size PASS; H1 FAIL; D0 sensitivity row (119 tasks, +0.01961) | Formal report Tables 7, 12; D0 | CONFIRMATORY |
| T5 | Family-level results | set_effect 0.3917/0.3917 Δ0.0000 (5/30/5); rename 1.0/1.0 Δ0 (0/40/0); migrate 0.6917/0.7500 Δ+0.0583 (13/18/9); breadth verdict FAIL | Formal report Table 8 | CONFIRMATORY outcome rows; migrate attribution row marked exploratory (C0) |
| T6 | **Treatment-state matrix** (core table) | Rows rename/set_effect/migrate × columns Exposure/Attempt/Acceptance/Intended transition/Obligation alignment/Outcome/Interaction burden | P5 publication table; this draft §6.1 | Post-confirmatory exploratory + methodological |
| T7 | Semantic adoption (HYBRID) | set_effect 81/120 adopted (45 PASS 55.6%; non-adopted 2/39 5.1%); rename 120/120 (180 ok/0 rejected); migrate 120/120 attempted (6 ok/329 rejected, 5 sessions); neutral 0/144 | Formal report Table 10; B-stage | Post-confirmatory exploratory (descriptive, non-causal) |
| T8 | set_effect obligation-level analysis | Δ_OBL001/2/3 = 0, Δ_uncovered = 0, Ψ = 0, p = 1 (main n=39; sensitivities); OBL-002 absolute pass TEXT 47/83 (56.6%) vs HYBRID 47/82 (57.3%); 71 information-carrying sessions; 0 tasks discriminative only at obligation level; adopted-but-failing 34 OBL-002-only | P3 results JSON/MD | Post-confirmatory exploratory |
| T9 | rename paired efficiency | Median paired diffs and pair-favor fractions for tokens/reasoning/turns/tools/checks/writes; relative reduction 14.4%; ceiling note 120/120 both arms | P0 result JSON/MD | Post-confirmatory exploratory |
| T10 | TV-32 diagnostic and neutral safety | TV32 PASS by arm (77/96, 80/96, 80/96) and median tokens/turns (incl. and excl. C001); Δ_neutral 0.0000; unexpected adoption 0/144 | TV32 comparison; D0; formal report Table 9 | Post-confirmatory exploratory (TV32); CONFIRMATORY (neutral gates) |

**Appendix tables.** Provenance/freeze chain with commit SHAs and artifact SHAs; P7 power summary (decision B, 288-cell grid, feasible cells 1152 sessions + 192 calibration); static moderator associations (Spearman table from C3); C1 construct verdicts (C001 defect; C028–C051 valid hard tasks); wording rules from D0.

**Formatting constraints.** Use exact values; no rounding that changes sign or threshold crossings; no pooled raw-rate table as a primary result; every exploratory table carries a "POST-CONFIRMATORY / EXPLORATORY — descriptive, not a confirmatory gate" footnote; migrate rows carry "treatment not delivered" footnotes.
