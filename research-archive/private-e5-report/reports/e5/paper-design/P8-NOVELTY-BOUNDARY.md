# P8 — Novelty Boundary

**Record:** `E5_P8_NOVELTY_BOUNDARY_01`

**Label:** PAPER-SYNTHESIS / ZERO-MODEL-CALL. This document is part of the P8 related-work and novelty audit for Paper 1. It does not modify any CLOSED/FROZEN E5 artifact and makes no model calls.

**Contribution under audit.** The proposed ALVA methodological contribution is the claim that

> experimental interpretation of agent semantic-tool studies requires validating that the treatment itself was mechanically deliverable — i.e., that executor acceptance, the intended semantic transition, propagation, preservation, and convergence hold — before outcome differences can be attributed to the affordance.

The audit asks whether this claim is (a) already established, (b) partially established, (c) a synthesis of existing ideas, or (d) a defensible incremental methodological contribution, relative to prior work in four categories: task-side validity, model-side tool reliability, harness/interface effects, and experimenter-side treatment fidelity.

Companion artifacts: `P8-RELATED-WORK-MATRIX.csv/.md/.json`, `P8-CITATION-VERIFICATION.json`, `P8-RELATED-WORK-DRAFT.md`.

---

## Audit conclusion

**The contribution is a defensible incremental methodological contribution with a partial conceptual antecedent.** The core *idea* that interventions must be checked for delivery is established in clinical and behavioral intervention research (W15 Borrelli; W16 Gresham). The *instantiation* for computational agent-tool experiments — executable bidirectional gates on a semantic code-editing executor plus a realized-treatment census, demonstrated on a completed 1104-session experiment whose three treatment families fell into three different treatment states — is not established in any verified prior work located by this audit. The main body of agent/benchmark literature treats task validity (W01–W04) and tool-use reliability (W05–W10, W17) as evaluation properties of benchmarks or models, and treats harness/interface differences as sources of variance or as interface treatments (W11–W14), without making the executor's acceptance and realized semantic transition the audited object of an experimental method.

---

## A. Strongest defensible novelty statement

> **ALVA operationalizes treatment fidelity for agent semantic-tool experiments and demonstrates, on a completed confirmatory experiment, that a realized-treatment audit is load-bearing for outcome interpretation. E5's three semantic families instantiate three distinct treatment states — a functioning and aligned route (`rename_entity`), a functioning but partially obligation-covering route (`set_effect`), and a systematically non-functional route (`migrate_signature`) — and the family whose raw task-level difference was largest (`migrate_signature`, +0.058) is exactly the family whose semantic affordance mechanical canonical invocations showed was never delivered (60/60 rejected). Without the treatment-state audit, that family-level difference would be the natural candidate for a causal affordance effect; with it, the difference is interpretable only as a deployed-interface contrast in which the semantic route did not function.**

This statement is defensible because:

1. Every load-bearing element is verified prior work or recorded E5 evidence: canonical invocation reproduction (C0, 40 tasks, 60 invocations, 0 ok / 60 rejected), adoption census (120/120 sessions attempted, 6 ok calls in 5 sessions), obligation-level scoring (P2/P3), paired efficiency (P0), and confirmatory verdicts (H1 FAIL, BREADTH FAIL).
2. It claims an *operationalization plus demonstration*, not the invention of treatment fidelity as a concept.
3. It is bounded to semantic code-editing affordances in the ALVA pool and to the executable checks E5 actually ran.

## B. Weaker fallback novelty statement

> **ALVA documents a concrete failure mode for agent-tool experiments — a semantic executor that can be systematically non-functional while appearing adopted — and proposes a minimal mechanical pre-validation checklist (canonical valid invocations must succeed; canonical invalid invocations must fail closed; realized treatment must be counted separately from exposure and attempt) for semantic-agent evaluations.**

The fallback does not claim that the checklist is novel in every component. It claims a demonstrated failure mode plus a concrete, transferable protocol (P4) and a publication-table synthesis (P5) that the agent literature does not currently provide. The fallback should be used if reviewers reject the stronger framing as "treatment fidelity under a new name": the paper's incremental value then rests on the executable instantiation and the empirical demonstration, not on the term.

## C. Claims that should NOT be made

1. **"We introduce treatment fidelity for experiments."** False; the concept is established in clinical and behavioral research (W15, W16). ALVA introduces an *executable operationalization for agent semantic tools*, not the concept.
2. **"Benchmarks lack validity checking / task correctness checking."** False and unsupported; task-side validity, contamination, solvability, and execution-environment validity are active concerns (W01–W04).
3. **"Model tool reliability / tool-use evaluation is unstudied."** False; W05–W10 and W17 study tool selection, invocation, and trajectory reliability extensively.
4. **"Harness/interface effects were first discovered here."** False; W11–W14 establish that interfaces and harnesses matter and are a source of evaluation variance.
5. **"The E5 treatment-fidelity protocol was preregistered before E5."** False; the protocol (P2/P4) is a post-confirmatory methodological synthesis. E5 itself was preregistered as a TEXT/HYBRID confirmatory experiment, not as a treatment-fidelity audit.
6. **"The framework is validated as a causal theory."** Unsupported; it is a methodological synthesis demonstrated on one experimental program (ALVA E5) with three families.
7. **"A broken migrate executor proves harnesses dominate semantic leverage in general."** Unsupported; reliability is the dominant *interpretive boundary* in E5, not a proven general mechanism, and there was no randomized manipulation of reliability (D0 wording rule).
8. **"Semantic tools reduce cost in general."** Unsupported; the 14.4% paired token reduction is a ceiling-level rename_entity result only.
9. **"Obligation-level scoring revealed a hidden positive set_effect effect."** False; obligation-level deltas are exactly zero (P3).
10. **"migrate_signature improves HYBRID over TEXT."** False; the family-level +0.058 cannot be attributed to the affordance because the treatment was not delivered (C0).

## D. Nearest prior work and exact distinction

| Nearest work | Category | What it establishes | Exact distinction from ALVA |
| --- | --- | --- | --- |
| Borrelli (2011), J Public Health Dent, DOI 10.1111/j.1752-7325.2011.00233.x | 4 — experimenter-side treatment fidelity | Fidelity dimensions (design, training, delivery, receipt, enactment) and their assessment/monitoring in public-health trials | Conceptual ancestor. Borrelli does not provide executable acceptance gates or realized-treatment census for computational tools; ALVA operationalizes the fidelity concept for agent semantic-tool experiments with mechanical checkable postconditions (valid → accept + transition; invalid → reject/fail closed). |
| Gresham (2009), School Psychology Review 38(4), 533–540 | 4 — treatment integrity | Treatment integrity as procedural reliability of behavioral intervention delivery | Same conceptual lineage as Borrelli. Gresham's measurement tradition is human-delivered behavioral interventions; ALVA's target is an executor-interpreted semantic code-editing affordance with deterministic, reproducible postcondition checks. |
| Jimenez et al. (SWE-bench, ICLR 2024) | 1 — task-side validity | Real-repo issue resolution with execution environments; acknowledges environment/test-command validity as construction concern | SWE-bench validates task/test infrastructure; it does not audit the semantic mutation tool used by the agent (agents use arbitrary edit interfaces) nor gate executor acceptance of a designed affordance. |
| Yao et al. (τ-bench, ICLR 2025) | 2 — model-side tool reliability | pass^k reliability metric for tool-agent-user interaction; trajectory-level reliability; state-based evaluation | τ-bench evaluates *agent* reliability against user/policy constraints. ALVA separates the *tool treatment* layer: whether the executor accepted canonical valid calls, performed the intended transition, and rejected invalid calls — measured independently of model behavior. |
| Vats (Scaffold Effect, 2026, DOI 10.5281/zenodo.19819492) | 3 — harness/interface effects | Harness choice can drive larger cost variance than model upgrades in terminal-benchmark evaluation | Demonstrates harness as a variance source between evaluations. ALVA's claim is different: within one frozen harness, the experimenter must validate whether the harness's semantic tool delivers the intended mutation; E5 shows a harness tool that failed 60/60 canonical invocations while appearing adopted. |
| Kapoor et al. (AI Agents That Matter, arXiv 2407.01502) | 3 — evaluation practice | Agent evaluations need cost reporting, holdouts, standardization; narrow accuracy focus is misleading | General evaluation-practice criticism. ALVA contributes a specific missing practice — treatment-delivery validation — plus a completed worked example with obligation-level and realized-treatment evidence. |

**Exact distinction in one sentence.** Prior work establishes that tasks must be valid, that models must invoke tools reliably, and that harnesses vary; no verified prior work mechanically validates the semantic treatment tool itself — valid canonical invocations succeed, invalid invocations fail closed, and the realized treatment is counted separately from exposure — and then uses that audit to reclassify the empirical results of a completed confirmatory experiment (as E5 does for rename/set_effect/migrate).

---

**Status of all four categories in the audit:** every matrix row (W01–W17) was verified by web retrieval of the source/abstract page (see `P8-CITATION-VERIFICATION.json`); no citation is included on title-only inference.
