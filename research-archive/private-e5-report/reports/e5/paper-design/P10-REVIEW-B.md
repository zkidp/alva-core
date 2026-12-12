# P10 — Hostile Review B: Causal-Inference Skeptic

**Record:** `E5_P10_REVIEW_B_01`.

**Reviewer stance.** Strong causal-inference / experimental-methods perspective; primary challenge: *"Does finding a broken migrate executor justify a general methodological framework?"*

**Reviewed object.** `PAPER1-DRAFT-V0.md`.

---

## B1 — "One broken tool in one harness does not justify a general framework."

- **Challenged claim.** Primary contribution as a general methodological requirement ("an evaluation should … validate … treatment fidelity") beyond ALVA.
- **Exact supporting evidence in the paper.** Section 7 presents the five-layer protocol and bidirectional rule as a protocol; §9.2 admits it is "synthesized from one experimental program"; §11 claim 5 keeps the interpretation boundary. But §7 is written in prescriptive general voice ("Before any model experiment evaluates a semantic-tool treatment, an evaluation should …"), which overstates the evidentiary base.
- **Strongest alternative explanation.** The migrate failure demonstrates a bug in one executor; generalizing from n=1 broken tool to a requirement for all semantic-tool experiments is induction from a single case.
- **Does current evidence resolve it?** Not fully. What E5 establishes: within ALVA, treatment-state classification (three states across three families) is consistent with, and changes the reading of, the numerical results. What E5 does not establish: that other harnesses/tools fail at comparable rates or that the protocol is portable. The framework is a methodological synthesis, not a tested theory.
- **Required wording downgrade if unresolved.** (a) Add an explicit status line to §7: "METHODOLOGICAL SYNTHESIS — a protocol proposal demonstrated on one experimental program (ALVA E5), not a theory validated by that program." (b) Replace prescriptive "should" in §7.1 with conditional framing where it states what ALVA's protocol requires, plus a sentence that portability to other harnesses/languages is untested. (c) In §1.3, mark the primary contribution "demonstrated in one program; independent preregistration required for generality."
- **Is a new experiment genuinely necessary?** No — provided the generality claims are downgraded as above. A framework can be proposed and demonstrated on one program without a second program; the paper must simply not claim validation beyond it.

## B2 — "The confirmatory null does not validate your framework; nulls are consistent with low power or ceiling/floor tasks."

- **Challenged claim.** Any implicit reading that H1 FAIL strengthens the treatment-fidelity story.
- **Exact supporting evidence in the paper.** Sections 5.6 and 9.4 explicitly say the null does not establish equivalence and that nonsignificance is not evidence; §9.1 lists statistical scope limits.
- **Strongest alternative explanation.** The pooled null could reflect a genuinely small effect, an underpowered design at the +0.15 SESOI, or task difficulty artifacts (set_effect floor, rename ceiling); the framework's worth is not established by the null but by the audit's discriminative behavior (three states → three outcome readings).
- **Does current evidence resolve it?** Yes, provided the paper never uses the null as positive evidence for the framework. The audit's interpretive value stands on the migrate contrast (nonzero family delta in the non-functional state) and the set_effect contrast (zero family delta in the partial-coverage state), not on the pooled null itself.
- **Required wording downgrade if unresolved.** Add one sentence in §5.6: "The null is not evidence for the framework; the framework is supported by the treatment-state audit's ability to discriminate interpretation across families, reported as a post-confirmatory demonstration."
- **Is a new experiment genuinely necessary?** No.

## B3 — "Adoption is endogenous; your realized-treatment claims risk circularity."

- **Challenged claim.** Any claim that adoption→success associations (set_effect 55.6% vs 5.1%) support the semantic route.
- **Exact supporting evidence in the paper.** §6.2 explicitly labels the association descriptive and non-causal; §9.1 lists endogenous adoption as a threat; claim C15 in the crosswalk prohibits causal adoption wording.
- **Strongest alternative explanation.** Smarter agents adopt and succeed; adoption is a proxy for model competence, not a cause. The migrate census also shows attempt/adoption can be decoupled from function.
- **Does current evidence resolve it?** Yes, as long as the paper uses adoption only as a census (attempts, acceptances, rejections) and as a descriptive pattern — never as an estimate of an affordance effect. The realized-treatment layer of the framework is about *whether the treatment occurred*, not about estimating its causal effect from observed adoption.
- **Required wording downgrade if unresolved.** Delete any residual sentence implying adopted sessions demonstrate tool efficacy; C15's allowed wording is the ceiling. Add a footnote: "realized treatment is a precondition for interpretation, not an estimate of treatment effect."
- **Is a new experiment genuinely necessary?** No.

## B4 — "The migrate +0.058 family delta could be caused by prompt/tool-surface context (the tool being listed), not by the tool failing or succeeding; you cannot rule it out."

- **Challenged claim.** The paper's statement that migrate's outcome "cannot be attributed to the semantic affordance."
- **Exact supporting evidence in the paper.** §6.3 lists exactly this alternative (prompt/tool-surface context effects, attempt-and-reject feedback, sampling noise) as unseparable in the frozen design; §9.2 says no claim about a functioning migrate treatment is possible.
- **Strongest alternative explanation.** The HYBRID prompt names a tool and the model tries it; rejection feedback changes the trajectory; either could shift outcomes without any working affordance. Since executor acceptance failed, the affordance-level causal question is untestable in E5 by construction.
- **Does current evidence resolve it?** Yes for the paper's claim, which is a *negative* attribution statement (do not credit the affordance), not a positive claim about what did cause the delta. The paper cannot and does not claim to explain the +0.058.
- **Required wording downgrade if unresolved.** Keep "cannot be attributed to the affordance"; add "and no candidate explanation (context effects, feedback, noise) is separable in this design." This is already implied; make it a separate sentence in §6.3.
- **Is a new experiment genuinely necessary?** The only design that could separate these is a repaired-migrate study; P7 concluded that study is currently underpowered/too expensive (decision B) and it is NOT AUTHORIZED. For the paper's bounded claims, no new experiment is necessary.

## B5 — "Obligation-level zero deltas with p = 1 are presented as evidence of no difference; you cannot claim equivalence from a null."

- **Challenged claim.** C06/§6.2 wording "obligation-level deltas are exactly zero … no masked effect."
- **Exact supporting evidence in the paper.** The deltas are point estimates of exactly 0.0 over the scorable population with p = 1.0 under sign-flip; §6.2 also says a non-significant comparison is not evidence of equality for the absolute OBL-002 rates.
- **Strongest alternative explanation.** Small task count (39) and coarse scoring (3 replicates) make the design insensitive to small obligation-level effects; "exactly zero" describes the observed statistic, not the estimand.
- **Does current evidence resolve it?** Partially. The claim "binary scoring did not mask a positive treatment effect of preregistered size on the covered obligation" is the defensible reading; the claim "there is no obligation-level difference anywhere" is too strong. The paper mostly uses the defensible form ("finer-grained rescoring did not rescue the HYBRID hypothesis") but should consistently report the deltas as observed statistics with population bounds.
- **Required wording downgrade if unresolved.** Standardize the sentence to: "the observed obligation-level deltas were exactly 0 with p = 1 under the frozen permutation procedure; this provides no evidence that binary scoring masked an arm difference in the scorable set_effect population." Avoid "proves equality at obligation level."
- **Is a new experiment genuinely necessary?** No.

## B6 — "The treatment-state classification is itself post hoc; you classified families after seeing outcomes."

- **Challenged claim.** That the treatment-state matrix (§6.1) is an objective decomposition rather than an outcome-informed narrative.
- **Exact supporting evidence in the paper.** The executor diagnostics (C0) used canonical arguments derived from frozen references with no outcome information; the P2 protocol was frozen before obligation computations; the static feature set was outcome-blind. However, the *selection* of which diagnostics to run and which families to label was post-confirmatory.
- **Strongest alternative explanation.** The framework was built to explain the observed pattern (migrate nonzero, rename ceiling, set_effect zero), so its fit to E5 is partly circular.
- **Does current evidence resolve it?** Not fully. The mechanical gates themselves are outcome-independent (a canonical valid invocation either is accepted or is not), which anchors the classification; but the paper's claim that the classification "explains" heterogeneity should be labeled post-confirmatory/exploratory and the framework's independent value requires prospective application.
- **Required wording downgrade if unresolved.** Add to §6.0: "The treatment-state classification is post-confirmatory: the mechanical probes are outcome-independent, but the framework's predictive value is untested until it is applied prospectively." Mark the matrix as an exploratory post-hoc decomposition.
- **Is a new experiment genuinely necessary?** Not for Paper 1 with that downgrade; an independent prospective application is the natural follow-up (already in Future Work).

---

## Reviewer B verdict

The migrate failure is evidence for the framework only in the narrow, well-hedged sense the paper mostly uses: it demonstrates a failure mode and shows the audit changes interpretation of an existing result. The paper is supportable without a new experiment only if §7 is explicitly labeled a methodological synthesis demonstrated on one program, adoption is never treated as an effect estimate, and the obligation-level nulls are described as observed statistics rather than equivalence proofs. A repaired-migrate study would resolve the migrate causal question but is not required to support the paper's bounded claims, and P7 already shows it is underpowered/expensive.

**Action for claim revision memo:** wording downgrades B1, B3, B5, B6 (framework generality; adoption causality; obligation-level wording; post-hoc classification status).
