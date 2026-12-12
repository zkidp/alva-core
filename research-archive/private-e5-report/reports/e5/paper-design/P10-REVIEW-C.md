# P10 — Hostile Review C: Empirical-Value Skeptic

**Record:** `E5_P10_REVIEW_C_01`.

**Reviewer stance.** Strong empirical-AI venue; primary challenge: *"Why does rename efficiency matter if correctness is at ceiling, and are the results sufficiently general?"*

**Reviewed object.** `PAPER1-DRAFT-V0.md`.

---

## C1 — "rename_entity is at correctness ceiling in both arms; the efficiency signal lives exactly where correctness cannot differ, so it is the least interesting population."

- **Challenged claim.** Bounded secondary result: rename reduces paired interaction burden at ceiling correctness.
- **Exact supporting evidence in the paper.** §6.4: TEXT 120/120, HYBRID 120/120; paired median token −10,799 (14.4%), −2 turns, −1 text write; 180 ok / 0 rejected; 120/120 adoption.
- **Strongest alternative explanation.** At the ceiling, tasks are easy for both interfaces; the tool's savings may vanish or reverse when correctness headroom exists, when the model must repair a wrong tool application, or when adoption is imperfect. The ceiling also means the result cannot speak to the primary question (correctness).
- **Does current evidence resolve it?** For the claim as bounded, yes: the paper explicitly limits the result to correctness-ceiling rename tasks and labels efficiency secondary/descriptive, and the paired same-replicate design plus the 0-rejection census removes the main mechanical confounds. For any generalization to non-ceiling tasks, no.
- **Required wording downgrade if unresolved.** Keep the boundary sentence in §6.4 and add: "This result does not bear on correctness questions; it shows that when correctness is already at ceiling, a functioning semantic route can lower interaction cost without risk." Do not title or abstract the paper around efficiency as the headline contribution.
- **Is a new experiment genuinely necessary?** Only if the paper claimed efficiency at non-ceiling difficulty; it does not. No.

## C2 — "Tokens are a weak, gameable proxy for cost; you have no latency or wall-clock measure, so 'efficiency' is over-claimed."

- **Challenged claim.** Token/turn/tool/check/write reductions as "interaction burden" evidence.
- **Exact supporting evidence in the paper.** §9.1: per-call latency/wall-clock time unavailable in the frozen schema and not estimated; §6.4 reports tokens, turns, tool calls, checks, and writes only; the P0 record reports median/mean diffs and pair-favor fractions from frozen usage files.
- **Strongest alternative explanation.** Token counts can be influenced by prompt length, caching, and model variance; without latency, "burden" is partially measured.
- **Does current evidence resolve it?** Partially. The paper already avoids the word "faster" and claims only reductions in recorded interaction metrics; but the term "interaction burden" should be explicitly defined as "recorded interaction metrics (tokens, reasoning tokens, turns, tool calls, checks, writes)" wherever first used, and the paper should not use "cost" as a synonym for tokens without saying so.
- **Required wording downgrade if unresolved.** In §6.4 and the abstract, replace bare "efficiency" with "recorded interaction burden"; add "(latency was not recorded)" once in Methods/provenance and once where the token claim appears.
- **Is a new experiment genuinely necessary?** No; the claim is about recorded metrics.

## C3 — "One model, one typed experimental language, 40 ceiling tasks per family: none of your results generalize; why should a top venue care?"

- **Challenged claim.** Any implicit cross-model/cross-language generality of the findings or the framework.
- **Exact supporting evidence in the paper.** §9.1 external-scope limitation; §10.2 independent preregistration on a second model/program listed as future work; §1.3 and Abstract bound claims to ALVA.
- **Strongest alternative explanation.** The framework could be ALVA-specific: other harnesses may validate tools properly; other models may adopt differently; typed-langauge fixtures may be unrepresentative.
- **Does current evidence resolve it?** Not for generality — and the paper does not claim generality. What is generalizable in principle is the *protocol structure* (five layers, bidirectional gate, realized-treatment census), presented as a methodological proposal. A top venue will care only if the paper's value is read as the demonstration's interpretive lesson plus the reusable protocol, not as empirical generality.
- **Required wording downgrade if unresolved.** Add an explicit generality statement in §1.3 or the abstract: "Empirical claims are ALVA/E5-scoped; the protocol is proposed for portability but has not been validated outside this program." Ensure "single model" is stated in the Methods (it is) and in the abstract (add if missing).
- **Is a new experiment genuinely necessary?** For Paper 1's bounded claims, no. A second-model or cross-language demonstration would strengthen the framework's generality claim but is not required if that claim is not made.

## C4 — "Too many post-hoc analyses (adoption census, obligation scoring, executor probes, moderator features, TV32); the paper risks undisclosed exploration masquerading as evidence."

- **Challenged claim.** Status labels that let post-confirmatory analyses appear confirmatory.
- **Exact supporting evidence in the paper.** Labels CONFIRMATORY / POST-CONFIRMATORY / EXPLORATORY / METHODOLOGICAL SYNTHESIS / OPEN HYPOTHESIS are used throughout; §7.4 states the fidelity protocol was authored after E5; P2 protocol and P0 result lock were frozen before their computations; C3 features were outcome-blind.
- **Strongest alternative explanation.** Labeling discipline can be cosmetic; the *selection* of which exploratory analyses to run and report was outcome-informed, and only positive or clean findings may be emphasized (e.g., rename efficiency vs set_effect zero deltas).
- **Does current evidence resolve it?** Partially. The frozen protocols (P2, P0 lock, outcome-blind feature freeze) address pre-specified vs post-hoc within the exploratory stage, and the paper reports several null/negative exploratory results (set_effect deltas zero; radius unsupported; TV not low-cost), which reduces cherry-picking concern. What cannot be resolved textually: the exploratory analyses are not a preregistered battery.
- **Required wording downgrade if unresolved.** Move all non-confirmatory analyses into a single labeled "Post-confirmatory analyses" section or appendix with one paragraph explaining which parts were frozen before computation (P2 protocol, P0 lock, feature freeze) and which were selected after outcomes (family choice of diagnostics, moderator set). Keep confirmatory sections free of exploratory evidence.
- **Is a new experiment genuinely necessary?** No; this is an exposition/structure fix, not an evidence gap.

## C5 — "The paper's main positive is a secondary metric at ceiling; the confirmatory result is a null; is there enough empirical content to publish?"

- **Challenged claim.** That Paper 1 has a publishable contribution at all.
- **Exact supporting evidence in the paper.** The contribution is explicitly methodological: a treatment-state audit that changes the interpretation of a completed experiment; the migrate arm is the demonstration that a nonzero family-level result can be non-attributable, and the set_effect arm demonstrates the obligation-level negative-result discipline.
- **Strongest alternative explanation.** For a venue whose bar is empirical effect discovery, the paper will look like a null result plus auxiliary analyses.
- **Does current evidence resolve it?** Yes only if the venue accepts methodological/case-study contributions. The paper must lead with the framework and the three-state demonstration, not with the null or the ceiling efficiency result. If it leads with either, it loses to stronger effect-discovery papers.
- **Required wording downgrade if unresolved.** Keep the contribution statement in the first paragraph of the abstract as methodological ("we propose and demonstrate a treatment-fidelity protocol for agent semantic-tool experiments"), place the rename result as a bounded secondary finding, and state plainly in the conclusion that the empirical contribution is the treatment-state decomposition, not an effect-size claim.
- **Is a new experiment genuinely necessary?** Not for the methodological framing. If the authors decided to reposition Paper 1 as an empirical "efficiency advantage" paper, C1/C2 would force a targeted non-ceiling replication — that would be a different paper.

---

## Reviewer C verdict

The empirical content is sufficient for a methodological/case-study paper whose primary claim is the treatment-state audit and whose effect claims are all bounded and labeled. The rename efficiency result should remain secondary and ceiling-bounded; cost language must be limited to recorded metrics; generality claims must be explicit non-claims. No new experiment is needed for the paper as framed. If the framing shifts to "HYBRID efficiency advantage" or "framework validated beyond ALVA," then a targeted non-ceiling replication and a second-program application respectively would be required — either would move the decision to B.

**Action for claim revision memo:** wording downgrades C2, C3, C4 (interaction-burden definition; explicit non-generality; exploratory-analysis structure) and a framing directive (abstract/conclusion lead with the methodological contribution).
