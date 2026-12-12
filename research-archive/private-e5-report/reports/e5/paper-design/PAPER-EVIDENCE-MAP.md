# P6 — Paper Evidence Map

**Record:** `E5_P6_EVIDENCE_MAP_01`

Every proposed claim is listed with evidence source, status (confirmatory / exploratory / methodological / hypothesis), supporting family/study, limitation, allowed wording, and prohibited wording. CSV companion: `PAPER-EVIDENCE-MAP.csv`.

## E1 — No general HYBRID correctness advantage

- Source: formal report §22/§25/§32; frozen result index.
- Status: confirmatory.
- Supporting: E5 primary analysis (120 applicable tasks).
- Limitation: task unit small per family; nonsignificance is not equivalence.
- Allowed: "E5 did not confirm a general correctness advantage for HYBRID; H1 failed."
- Prohibited: "HYBRID has no benefit" / "TEXT is superior" as a confirmed general claim.

## E2 — rename_entity paired efficiency at ceiling

- Source: P0 (`P0-RENAME-EFFICIENCY-RESULT.json` / `.md`).
- Status: exploratory (post-confirmatory), publication-ready secondary positive.
- Supporting: rename_entity, 40 tasks / 120+120 sessions.
- Limitation: correctness ceiling pool; no generalization to non-ceiling tasks or other families; efficiency, not correctness.
- Allowed: "On correctness-ceiling rename tasks, the functioning semantic route reduced paired interaction burden without sacrificing correctness (median paired tokens −10,799; 14.4% relative to TEXT median)."
- Prohibited: "semantic mutation is generally cheaper"; obsolete "20.7%" figure.

## E3 — migrate_signature systematic executor defect

- Source: C0 / `MIGRATE-TREATMENT-FIDELITY.json`, P5 matrix.
- Status: exploratory/methodological (mechanical reproduction).
- Supporting: migrate_signature, all 40 formal tasks.
- Limitation: diagnosis of the frozen executor implementation; does not evaluate a repaired tool.
- Allowed: "Canonical migrate_signature invocations were rejected 60/60 (executor defect); the family-level outcome cannot be attributed to the affordance."
- Prohibited: "migrate_signature improves HYBRID over TEXT."

## E4 — set_effect obligation-level null and OBL-002 bottleneck

- Source: P2/P3 (`P3-OBLIGATION-LEVEL-RESULTS.json`, `.md`).
- Status: exploratory (post-confirmatory).
- Supporting: set_effect, 40 formal tasks (39 scorable; C001 verifier defect).
- Limitation: obligation scoring restricted to sessions with parsed predicates; floor tasks dominate the OBL-002 pattern.
- Allowed: "Obligation-level deltas were zero (Δ_OBL001/2/3 = 0, Ψ = 0, p = 1); adopted-but-failing sessions and TEXT failures both concentrate on OBL-002."
- Prohibited: "binary scoring masked a positive set_effect treatment effect."

## E5 — C001 verifier defect (9 sessions)

- Source: C1 (`SET-EFFECT-CONSTRUCT-VERDICT.json`), D0 (`E5-D0-C001-SENSITIVITY.json`).
- Status: exploratory/methodological.
- Supporting: set_effect C001 across TEXT/HYBRID/TV.
- Limitation: affects only C001; sensitivities leave all verdicts unchanged.
- Allowed: "C001's nine formal sessions were unevaluable due to a verifier path defect."
- Prohibited: treating C001 outcomes as task evidence.

## E6 — Static-radius moderation unsupported

- Source: C2/C3 (`E5-STATIC-MODERATOR-ANALYSIS.md`, `E5-MODERATOR-SENSITIVITY.json`).
- Status: exploratory (outcome-blind feature freeze; post-freeze moderation).
- Supporting: all 120 applicable tasks.
- Limitation: radius confounded with family; migrate family broken; within-family correlations weak.
- Allowed: "Static semantic-radius features did not explain observed heterogeneity."
- Prohibited: "semantic radius moderates leverage" as established.

## E7 — Tool Treatment-Fidelity framework

- Source: P4 (`P4-TOOL-TREATMENT-FIDELITY-PROTOCOL.md`), P5 (`P5-CAUSAL-CHAIN-*`).
- Status: methodological.
- Supporting: all three families (treatment-state audit).
- Limitation: framework synthesized from one experimental program; not yet validated by an independent preregistration.
- Allowed: "Tool exposure is not treatment; acceptance, intended transition, propagation, preservation, and convergence must be validated."
- Prohibited: presenting the framework as a tested causal theory.

## H1–H4 — Open hypotheses

- Sources: P6 hierarchy open hypotheses / P7 concept.
- Status: hypothesis.
- Limitation: require new experiments; not evidence.
- Allowed: "hypothesis: a functional migrate_signature treatment shows interaction-contrast growth with coordination burden."
- Prohibited: presenting hypotheses as conclusions.
