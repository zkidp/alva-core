# P10 — Hostile Review A: Novelty Skeptic

**Record:** `E5_P10_REVIEW_A_01`.

**Reviewer stance.** Strong software-engineering / agentic-AI venue; primary challenge: *"Is this merely benchmark validity, harness reliability, or tool-use reliability under a new name?"*

**Reviewed object.** `PAPER1-DRAFT-V0.md`.

---

## A1 — "Treatment fidelity is old clinical science; you renamed it."

- **Challenged claim.** Primary contribution: "Tool exposure is not treatment …" presented as the paper's contribution.
- **Exact supporting evidence in the paper.** Section 2.4 concedes the antecedent (Borrelli 2011; Gresham 2009) and labels the contribution an operationalization; Section 1.1 frames "an executable operationalization of treatment fidelity for agent semantic-tool experiments".
- **Strongest alternative explanation.** The core idea is genuinely prior art in clinical trials; the only novelty is terminology ("treatment fidelity for agents") plus a case study in which a tool failed.
- **Does current evidence resolve it?** Partially. The paper never claims to invent fidelity as a concept, and the executable instantiation (bidirectional mechanical gates, five separable layers, realized-treatment census with counts separate from attempts) is not present in the cited clinical or agent literature. What is not resolved: whether a venue that values only *conceptual* novelty will accept an *operationalization-plus-demonstration* as enough.
- **Required wording downgrade if unresolved.** Adopt the P8 fallback framing as the paper's spine: "we operationalize an established fidelity concept for agent semantic-tool experiments and demonstrate, on a completed experiment, that the operationalization changes outcome interpretation." Remove any sentence that could read as introducing fidelity for the first time (Abstract/§1.1 wording already mostly complies; make it explicit in the contributions list).
- **Is a new experiment genuinely necessary?** No. The distinction rests on what E5 already did (executor probes, censuses, obligation scoring). No additional data would change the conceptual relationship to the clinical literature.

## A2 — "This is just benchmark validity / benchmark hygiene (metadata leakage, verifier defect)."

- **Challenged claim.** That task-side validity work (W01–W04) leaves a gap that E5 fills.
- **Exact supporting evidence in the paper.** Sections 2.1 and 6.7 document the C001 verifier defect and the model-visible metadata-leak fix as task-side issues; Section 1.2 argues the audit extends to the treatment side.
- **Strongest alternative explanation.** The E5 integrity story (leak fix, verifier defects, qualifiers) is a particularly well-documented instance of benchmark construction quality — the same class of issue contamination and solvability audits already police — and the migrate finding is simply a broken harness tool, i.e., a harness bug, not a scientific contribution.
- **Does current evidence resolve it?** Partially. The paper's counterpoint is that C001 and the leak are *not* the contribution — they are documented defects handled additively. The contribution is the treatment-side probe (canonical valid/invalid executor invocations) applied to a *valid* pool: 216/216 qualified tasks with a 60/60 executor failure. That is a different object from task validity. What remains unresolved is whether the audience will see treatment-tool validation as a distinct layer from "execution-environment validity," which SWE-bench-style work already touches.
- **Required wording downgrade if unresolved.** State explicitly: "task-side validity audits the benchmark; treatment-side validity audits the tool offered to the model; both are needed, and this paper contributes the latter, not a claim that benchmarks are unvalidated." Do not frame E5's integrity fixes as contributions (they belong in provenance/appendix).
- **Is a new experiment genuinely necessary?** No.

## A3 — "Tool-use reliability research (T-Eval, tau-bench, ToolLLM) already evaluates invocation success step by step; you count 'rejected' calls the same way."

- **Challenged claim.** That no prior work separates model attempts from executor acceptance.
- **Exact supporting evidence in the paper.** Sections 2.2 and 6.3: E5's live-run census (335 calls, 6 ok / 329 rejected) and the C0 canonical reproduction (60/60 rejected) with an executor root-cause diagnosis.
- **Strongest alternative explanation.** Stepwise tool evaluation already scores rejection/acceptance per call (e.g., T-Eval's execution stage; tau-bench's reliability counting), so counting rejections is incremental. The genuinely new step is not the count but the *canonical executor probe independent of the model* and the *reclassification of a task-level result* on its basis.
- **Does current evidence resolve it?** Yes, with one wording change. The paper should not say prior work never counted rejections; it should say prior work measures model-level invocation outcomes, whereas E5 adds an experimenter-side probe of the tool's canonical behavior plus an interpretive consequence (family delta not attributable to affordance). Section 2.2 wording mostly complies; tighten to avoid implying the rejection census itself is the novelty.
- **Required wording downgrade if unresolved.** Replace "does not mechanically validate the treatment tool" claims where they could be read as "does not count tool outcomes" with "does not probe the executor's canonical behavior independent of the model, nor reclassify arm-level results from that probe."
- **Is a new experiment genuinely necessary?** No.

## A4 — "Harness-effect work (Vats scaffold effect; AgentBench; AI Agents That Matter) already shows harnesses matter; migrate is just another harness effect."

- **Challenged claim.** That interface/harness reliability is a novel explanation of the E5 heterogeneity.
- **Exact supporting evidence in the paper.** Section 2.3 and the D0-derived wording rules (§9/§11, claim 5) present reliability as the dominant *interpretive boundary*, not a proven mechanism, with no randomized manipulation of reliability.
- **Strongest alternative explanation.** The migrate result is fully consistent with known harness variance; E5's contribution reduces to confirming, inside one benchmark, that a harness tool can be broken.
- **Does current evidence resolve it?** Yes, for the claim as bounded. The paper never claims to discover that harnesses matter; it claims a within-harness audit method and a demonstration that the audit changes interpretation. The scaffold-effect literature compares *across* harnesses; E5 freezes one harness and audits the tool inside it. Complementary, not duplicative.
- **Required wording downgrade if unresolved.** Keep the D0 sentence as-is; add one sentence in §2.3: "Scaffold-effect results show harnesses differ across evaluations; our migrate result shows a single frozen harness can fail to deliver one of its own advertised tools — a within-harness question those between-harness studies do not address."
- **Is a new experiment genuinely necessary?** No.

---

## Reviewer A verdict

The paper as written is defensible as an *incremental methodological contribution with a completed demonstration*, provided (i) the "operationalization, not invention" framing from P8 is used, (ii) benchmark-integrity fixes are moved to provenance rather than presented as contributions, and (iii) the migrate finding is framed as a within-harness treatment-delivery failure complementary to between-harness scaffold-effect work. Under those conditions no new experiment is required. If the paper instead claims conceptual novelty or that prior tool-evaluation work missed rejection counting, it should be rejected on novelty grounds.

**Action for claim revision memo:** wording downgrades A1–A4 (framing of the contribution; task-side vs treatment-side; rejection-census novelty; harness-effect complementarity).
