# P8 — Related-Work Draft

**Record:** `E5_P8_RELATED_WORK_DRAFT_01`

**Label:** PAPER-SYNTHESIS / ZERO-MODEL-CALL. Draft prose for the Paper 1 related-work section, organized around the four audit categories in `P8-RELATED-WORK-MATRIX.*`. All citations are verified in `P8-CITATION-VERIFICATION.json`; wording is written to be usable in Paper 1 with light editorial compression.

---

## 1. Task-side validity

Large parts of the agent-evaluation literature are concerned with whether a benchmark measures what it claims: whether tasks are solvable, tests are valid, environments are executable, and results are uncontaminated. Functional-correctness evaluation was established by HumanEval (Chen et al., 2021, arXiv:2107.03374), and real-repository issue resolution with execution environments was introduced at scale by SWE-bench (Jimenez et al., ICLR 2024, arXiv:2310.06770), which explicitly treats environment and test-command validity as construction concerns. Contamination is documented as a benchmark-integrity threat requiring per-benchmark measurement (Sainz et al., EMNLP 2023 Findings, arXiv:2310.18018), with a broader survey of contamination mechanisms and mitigations (Xu et al., 2024, arXiv:2406.04244).

What this category establishes: evaluation is only as valid as its tasks, tests, environments, and isolation from leakage. What it does not establish: whether the *treatment tool offered to the model* performed the intended semantic operation. A task can be perfectly valid while the experiment's semantic affordance is broken; the migrate_signature arm of E5 is the demonstration. Task-side validity is therefore necessary but not sufficient for interpreting a tool-treatment comparison.

ALVA relationship: E5 shares the concern with correctness measurement and added hidden-verifier qualification and per-session verifier evidence. Its increment is to extend the validity audit from the task/test side to the treatment side.

## 2. Model-side tool reliability

A second body of work asks whether language models can select, call, and reason with tools. Toolformer (Schick et al., 2023, arXiv:2302.04761) showed models can learn when to call APIs; Gorilla (Patil et al., 2023, arXiv:2305.15334) benchmarked accurate API-call generation with retrieval; ToolLLM (Qin et al., ICLR 2024, arXiv:2307.16789) scaled executable tool use to 16,000+ APIs with selection-planning-execution evaluation; T-Eval (Chen et al., ACL 2024, arXiv:2312.14033) decomposed tool-utilization capability into stepwise sub-skills; MINT (Wang et al., ICLR 2024, arXiv:2309.10691) evaluated multi-turn interaction with tools and feedback; τ-bench (Yao et al., ICLR 2025, arXiv:2406.12045) measured reliability with the pass^k metric under user and policy constraints; and a survey of tool learning with foundation models (Qin et al., 2023, arXiv:2304.08354) frames interface, execution, and evaluation practice as connected stages.

What this category establishes: tool *invocation* — selection, argument generation, and trajectory-level use — is a real, measurable model capability with reliability variance. What it does not establish: whether the executor that receives a call implements the intended semantics, propagates changes correctly, preserves unrelated state, and fails closed on invalid calls. In E5, model-side recognition of migrate_signature was effectively complete (attempted in 120/120 sessions, median first attempt at turn 5), yet the executor rejected 60/60 canonical invocations in mechanical reproduction; model-side tool-use metrics alone would misdescribe this as an adoption failure rather than a treatment-delivery failure.

ALVA relationship: ALVA shares the fine-grained, process-level orientation of T-Eval and τ-bench, but scores obligations *delivered by the treatment* and reports executor acceptance as a separate layer from model attempts.

## 3. Harness / interface effects

A third line of work treats the agent harness and tool interface as substantive variables or as sources of variance. ReAct (Yao et al., ICLR 2023, arXiv:2210.03629) established reasoning-acting interfaces as a paradigm; AgentBench (Liu et al., ICLR 2024, arXiv:2308.03688) compared models across heterogeneous agent environments and treated environment differences as evaluation variance; AI Agents That Matter (Kapoor et al., 2024, arXiv:2407.01502) argued that agent evaluations need cost reporting, holdouts, and standardization; and the Scaffold Effect (Vats, 2026, DOI 10.5281/zenodo.19819492) showed that harness choice can drive larger cost variance than model upgrades in terminal-benchmark evaluation.

What this category establishes: interface design and harness implementation are consequential for agent behavior and evaluation cost, and evaluations must therefore control and report them. What it does not establish: whether a specific semantic tool exposed by a harness *delivers its advertised mutation* under the frozen configuration. Harness-level variance studies compare different scaffolds; E5's migrate finding is different — a single frozen harness whose own semantic tool failed its canonical postconditions, discovered by auditing the tool rather than by comparing harnesses.

ALVA relationship: E5 froze the harness, runtime, prompts, and tool surfaces (H1–H3 harness fixes; SUPERSEDING-02) so that harness variance is controlled, then audited what the controlled harness's tools actually did. The contribution is complementary to scaffold-effect findings: control the harness (as those studies recommend) and also validate the tools inside it.

## 4. Experimenter-side treatment fidelity

The closest conceptual antecedent comes from intervention science rather than from AI. Treatment fidelity — the degree to which an intervention is delivered as designed — is an established methodological construct in clinical and public-health trials (Borrelli, 2011, DOI 10.1111/j.1752-7325.2011.00233.x), with a long behavioral-intervention tradition under the name treatment integrity (Gresham, 2009, School Psychology Review 38(4):533–540). Borrelli's framework distinguishes design, training, delivery, receipt, and enactment; fidelity assessment and monitoring are treated as requirements, not optional quality checks.

What this category establishes: for human-delivered interventions, interpreting outcomes requires verifying that the intended treatment was actually delivered. What it does not establish: an operationalization for computational agent-tool experiments. Clinical fidelity instruments cannot be applied directly to an executor that parses a typed program and applies a semantic mutation; there is no published executable analogue in the agent literature that this audit located in which canonical valid invocations must mechanically succeed, canonical invalid invocations must fail closed, and the realized treatment is counted separately from exposure and attempt.

ALVA relationship: E5 is that operationalization and demonstration. The P4 protocol separates reference solvability, obligation alignment, treatment fidelity, realized treatment, and outcome-granularity alignment, with bidirectional rules (valid → accepted and convergent; invalid → rejected). The three E5 families then play the role of a natural experiment in treatment states: functioning/aligned (rename_entity), functioning/partial-coverage (set_effect), and systematically non-functional (migrate_signature).

---

## Positioning summary

Each of the four categories supplies a necessary condition that the agent-tool literature already checks *somewhere*:

- tasks/tests/environments must be valid (category 1);
- models must invoke tools reliably (category 2);
- harnesses/interfaces must be controlled and reported (category 3);
- intended interventions must be delivered (category 4, clinical literature).

What is missing is a single experimental method that enforces all four *before* outcome interpretation, and specifically an executable treatment-fidelity gate for semantic code-editing tools. E5's methodological contribution is not a new statistical test or a new benchmark; it is the demonstration that the fourth condition changes how the first three are read. The paper should present the framework as a methodological synthesis (status: methodological), grounded in a completed confirmatory experiment whose verdicts are labeled confirmatory, with the treatment-state decomposition labeled post-confirmatory/exploratory, and with all cross-program generalization presented as open hypotheses.
