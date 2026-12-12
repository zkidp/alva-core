# When Is an Agent Tool a Valid Treatment? Validating Semantic Interventions in Coding-Agent Experiments

**Paper 1 Draft V1 — ALVA/E5 synthesis.** Record `E5_PAPER1_DRAFT_V1_01`.

**Evidence-status vocabulary.** **CONFIRMATORY** denotes the frozen preregistered E5 analysis. **POST-CONFIRMATORY / EXPLORATORY** denotes analyses performed after the confirmatory verdict, sometimes under a protocol frozen before that analysis. **METHODOLOGICAL SYNTHESIS** denotes the treatment-state framework developed after E5. **OPEN HYPOTHESIS** denotes a proposition requiring new evidence. These labels are not interchangeable.

> **Scope.** The empirical evidence is limited to ALVA E5: one pinned model, runtime, harness, task population, and execution protocol. We propose that the operational protocol is portable, but this paper does not validate it beyond ALVA/E5.

---

## Abstract

Agent-tool experiments often infer a tool effect from interface exposure and an observed arm contrast. That inference requires an additional condition: the intended treatment must actually be deliverable. We operationalize an established treatment-fidelity concept for agent semantic-tool experiments and demonstrate, on a completed 1,104-session experiment, that treatment-state validation changes what observed outcomes are scientifically entitled to mean. Our proposed bidirectional fidelity gate requires canonical valid invocations to succeed and invalid invocations to fail closed; the E5 audit itself uses the mechanical canonical probes actually recorded, realized-treatment censuses, semantic-transition evidence, and obligation alignment to reclassify observed outcomes. It is a methodological synthesis demonstrated within ALVA/E5, not a claim to have invented treatment fidelity or validated a general causal theory.

E5 compared raw text editing (TEXT) with a hybrid interface (HYBRID) exposing three optional semantic mutation tools on 168 independently authored tasks. The preregistered large correctness advantage was not confirmed: on 120 applicable tasks, the task-level difference was `+0.01944`, the one-sided exact sign-flip `p = 0.2163`, H1 failed, breadth failed, and E6 remained unauthorized. Neutral correctness and adoption safety passed. The confirmatory null is not evidence for the framework. The methodological contribution comes from the subsequent treatment-state audit and the different interpretive status it assigns to observed family-level outcomes.

The audit produced three distinct cases. For `migrate_signature`, canonical reference-derived invocations were rejected 60/60 times; its observed `+0.0583` family difference remains a deployed-interface contrast but is not attributable to the semantic affordance. For `set_effect`, the operation was deliverable and realized but covered only part of the task obligations; frozen obligation-level rescoring found `Delta_OBL001 = Delta_OBL002 = Delta_OBL003 = Delta_uncovered = Psi = 0` with permutation `p = 1`, so finer-grained scoring did not recover a HYBRID effect. For `rename_entity`, delivery, realization, and alignment passed: TEXT and HYBRID both achieved 120/120 correctness, while HYBRID reduced recorded interaction burden at that correctness ceiling (paired median `-10,799` total tokens, 14.4% relative to the TEXT median, with fewer turns, checks, and text writes). Latency was not recorded.

Treatment fidelity is necessary, not sufficient, for affordance-level causal attribution. Passing treatment-state validation does not prove causality; it establishes that attribution is not already invalidated by treatment non-delivery. Within one frozen experiment, validation separated a non-attributable contrast, an interpretable null, and a bounded positive interaction-burden result.

**Keywords:** coding agents; semantic tools; treatment validity; treatment fidelity; experimental methodology; obligation-level evaluation.

---

## 1. Introduction

### 1.1 From exposure to treatment

Coding-agent harnesses increasingly expose tools that operate above raw text: rename an entity, change an effect annotation, migrate a signature, or apply a refactoring. A typical evaluation compares an arm with the tool against an arm without it. If outcomes differ, the tool appears to be a natural explanation.

That interpretation compresses several empirical events into one label. The tool must be exposed; the agent must attempt it; the executor must accept the call; the intended semantic transition must occur; the treatment must be realized in the workspace; the transition must align with the obligation being evaluated; and only then is an outcome or interaction-burden contrast observed. A break anywhere before the endpoint changes what the final number is entitled to mean.

This paper asks a methodological question: **when is an exposed agent tool a valid experimental treatment?** We operationalize an established treatment-fidelity idea for semantic coding tools. Canonical valid interventions must succeed and reach specified semantic postconditions; invalid interventions must reject or fail closed; realized treatment must be distinguished from exposure and attempt; and treatment scope must be mapped to evaluated obligations.

Figure 1 places this contribution before the ALVA-specific forensic analysis. It separates **delivery validity** from **outcome and causal identification**. The boundary is deliberate: fidelity is a necessary condition for affordance-level attribution, not a sufficient condition for causality.

> **Figure 1 here.** Exposure-to-interpretation chain with the three E5 family overlays. Final specification and caption: `PAPER1-V1-FIGURE1-SPEC.md`.

### 1.2 Why E5 is an informative case

E5 was a completed, high-integrity controlled experiment, not a retrospective benchmark assembled to illustrate the framework. It compared TEXT with HYBRID on 168 formal tasks and 1,104 sessions using one pinned `gpt-5.6-luna` model identity, one frozen ALVA runtime, one harness, hidden verifiers, isolated workspaces, and a deterministic schedule. The large preregistered correctness effect did not replicate.

The completed evidence is unusually informative because the three advertised semantic operations occupied different treatment states. `migrate_signature` was attempted but not mechanically deliverable. `set_effect` was deliverable and sometimes realized but only partially aligned with the full obligation set. `rename_entity` was deliverable, realized, and aligned on a correctness-ceiling pool. The same experiment therefore shows why arm contrasts cannot be interpreted uniformly merely because the tools shared one interface and one experimental label.

This is not a salvage argument. The confirmatory null remains a null and is reported unchanged. The post-confirmatory audit contributes a different object: a rule for determining whether a numerical contrast is eligible for affordance-level interpretation.

### 1.3 Contributions

1. **Executable treatment-state operationalization (METHODOLOGICAL SYNTHESIS).** We adapt established treatment-fidelity concepts to agent semantic-tool experiments using bidirectional executor checks, semantic postconditions, realized-treatment censuses, and obligation alignment. Empirical validation is ALVA/E5-scoped; portability is proposed, not established.
2. **Completed three-state demonstration (POST-CONFIRMATORY / EXPLORATORY).** Under one frozen harness, `migrate_signature`, `set_effect`, and `rename_entity` respectively instantiate non-delivery, partial alignment with a null result, and aligned delivery with a bounded interaction-burden result.
3. **Interpretation rule and publication table (METHODOLOGICAL SYNTHESIS).** Treatment-state validation determines what an observed arm contrast can and cannot mean. Passing fidelity makes affordance-level interpretation eligible; it does not itself identify a causal effect.
4. **Disciplined negative and bounded positive evidence.** Obligation-level rescoring did not rescue `set_effect`; `rename_entity` preserved ceiling correctness while reducing recorded interaction burden. Neither result supports general semantic-tool superiority.

---

## 2. Related Work

Our related-work audit covers 17 verified sources and four distinct validity layers. Identifiers and verification records are frozen in `P8-RELATED-WORK-MATRIX.*`, `P8-CITATION-VERIFICATION.json`, and `PAPER1-CITATION-MAP.md`; V1 introduces no new external citation.

### 2.1 Task-side validity

Functional-correctness benchmarks and repository-level evaluations establish that task solvability, tests, execution environments, and contamination determine whether an endpoint is meaningful (Chen et al., 2021; Jimenez et al., 2024; Sainz et al., 2023; Xu et al., 2024). E5 shares these concerns through qualified task packages and hidden verifiers. The distinction is the audited object: task-side validity asks whether the task and endpoint are sound; treatment-state validation asks whether the intervention offered to one arm was delivered as designed.

### 2.2 Model-side tool reliability

Toolformer, Gorilla, ToolLLM, T-Eval, MINT, `tau`-bench, and the tool-learning survey study tool selection, argument generation, invocation, and trajectory reliability (Schick et al., 2023; Patil et al., 2023; Qin et al., 2024; Chen et al., 2024; Wang et al., 2024; Yao et al., 2025; Qin et al., 2023). These are model-side questions. A model can recognize and repeatedly call a tool while the executor cannot deliver the intended semantic transition, as occurred for `migrate_signature`. Attempt is therefore not realized treatment.

### 2.3 Harness and interface effects

ReAct, AgentBench, AI Agents That Matter, and the Scaffold Effect show that agent interfaces, environments, and harnesses affect outcomes and cost (Yao et al., 2023; Liu et al., 2024; Kapoor et al., 2024; Vats, 2026). We do not claim that harness effects are new. Our within-harness question is narrower: can each advertised treatment inside a frozen harness pass canonical delivery checks, and what interpretive status follows when it cannot?

### 2.4 Experimenter-side treatment fidelity

Treatment fidelity and treatment integrity are established concepts in clinical and behavioral intervention science (Borrelli, 2011; Gresham, 2009). They require interventions to be delivered and assessed as designed. Our incremental contribution is an executable operationalization for program-transforming agent tools: canonical valid calls must be accepted and reach semantic postconditions; invalid calls must fail closed; realized treatment must be counted separately from exposure; and treatment scope must align with the measured obligation. We do not claim conceptual invention, and we do not claim the protocol has been validated beyond ALVA/E5.

---

## 3. Experimental Trajectory

Three earlier ALVA studies motivate E5 but are not co-equal results of this paper. Study 1 showed that replacing text editing with full structured mutation was feasible but did not yield a stable correctness advantage and increased interaction cost. Study 2 found favorable but nonsignificant and heterogeneous estimates for richer operation granularity. E4 compared TEXT, TEXT+VERIFY, HYBRID, and FULL: correctness was 12/24, 12/24, 15/24, and 15/24, with the net HYBRID/FULL difference concentrated in two `set_effect` tasks. E4 therefore shortlisted TEXT and HYBRID and required a fresh independently authored confirmation. E5 is that confirmation.

---

## 4. E5 Design

### 4.1 Population, arms, and execution

E5 contained 216 independently authored candidates; after frozen qualification and seed-based selection, 168 tasks entered the formal experiment: 40 each for `set_effect`, `rename_entity`, and `migrate_signature`, plus 48 neutral tasks. TEXT edited source with ordinary file tools. HYBRID preserved TEXT and added the three optional semantic operations. TV was a diagnostic text-plus-semantic-observation arm on 32 frozen tasks. Three replicates produced 504 TEXT, 504 HYBRID, and 96 TV sessions.

The run used a single pinned model/runtime/harness: `gpt-5.6-luna`, high reasoning, the frozen `alva 0.14.1-preview.2` binary, frozen prompts and schemas, a 30-dispatch harness-local cap, isolated workspaces, and arm-blind hidden verifiers. All 1,104 scheduled observations were evaluated after two objective no-evidence provider failures received one protocol-governed recovery attempt each. Final integrity validation reported zero missing evidence, identity mismatch, arm violation, duplicate, overwrite, or fingerprint drift. The formal verifier fallback census classified 1,104/1,104 sessions and observed fallback entry in 0.

### 4.2 Frozen estimand and gates

For task `t` and arm `a`, `S(t,a)` is the fraction of three replicates that pass. The primary estimand is the mean paired HYBRID-minus-TEXT score over 120 applicable tasks. H1 required all of: `Delta_app >= +0.15`, one-sided exact paired sign-flip `p < .05`, and weak-null size validation PASS. Breadth required at least two families with `Delta >= +0.10` and none below `-0.10`. Neutral safety required correctness `Delta_neutral >= -0.10` and no more than 14/144 unexpected semantic adoptions.

---

## 5. Confirmatory Results (CONFIRMATORY)

This section contains only frozen confirmatory outcomes. The later fidelity framework and family diagnostics are not evidence for these verdicts and do not revise them.

### 5.1 Primary result

Raw session-level rates were TEXT 394/504 (78.17%), HYBRID 401/504 (79.56%), and TV 80/96 (83.33%). The pooled `+1.39` percentage-point HYBRID-minus-TEXT difference is descriptive, not the primary estimand.

At the task level over 120 applicable tasks, mean TEXT score was 0.6944 and mean HYBRID score was 0.7139:

| Confirmatory gate | Result | Verdict |
| --- | ---: | --- |
| `Delta_app` | `+0.01944` | below `+0.15` |
| HYBRID-better / tie / TEXT-better tasks | 18 / 88 / 14 | descriptive |
| Exact one-sided sign-flip | `p = 0.2163` | not `< .05` |
| Weak-null size validation | PASS | PASS |
| H1 | — | **FAIL** |

The confirmatory null is not evidence for the framework. The methodological contribution comes from the treatment-state audit and the different interpretive status it assigns to observed family-level outcomes.

### 5.2 Breadth and neutral safety

`set_effect` had `Delta = 0`, `rename_entity` had `Delta = 0`, and `migrate_signature` had `Delta = +0.0583`. No family reached `+0.10`; breadth therefore **FAILED**. Neutral correctness difference was `0.0000`, and unexpected HYBRID semantic adoption was `0/144`; both neutral safety gates **PASSED**. The frozen conjunction consequently yields **E6 NOT AUTHORIZED**.

The null is not equivalence, does not establish that semantic tools are useless, and does not establish TEXT superiority. It says the preregistered large, broad correctness advantage was not supported in this ALVA/E5 testbed.

---

## 6. Post-Confirmatory Evidence Boundary

Everything from this section through Section 8 is **POST-CONFIRMATORY / EXPLORATORY** unless explicitly labeled methodological synthesis.

The E5 hypotheses, tasks, schedule, model, prompts, schemas, and verifier outcomes were frozen before execution. The P2 obligation protocol was written after the confirmatory verdict but frozen before obligation scoring. P0 locked the authoritative rename metric before later paper synthesis. Static task features were extracted under an outcome-blind specification and frozen before the outcome join. Canonical executor probes were mechanical diagnostics on disposable copies and did not modify formal outcomes.

The choice to investigate treatment fidelity, the family-focused diagnoses, the treatment-state taxonomy, and the moderator questions followed the confirmatory result. They are exploratory or methodological synthesis, not preregistered E5 tests. The framework's predictive value has not been tested prospectively. This separation is structural as well as verbal: no exploratory statistic is used to change a confirmatory verdict.

---

## 7. Family-Level Treatment-State Audit (POST-CONFIRMATORY / EXPLORATORY)

### 7.1 `migrate_signature`: the contrast changes interpretive status

Before the treatment-state audit, `migrate_signature` had the largest observed family-level HYBRID-minus-TEXT task difference, approximately `+0.0583`. It was therefore the natural candidate for an affordance-benefit interpretation.

The mechanical audit changed what that number could mean. Reference-derived canonical invocations were run on disposable copies across all 40 formal tasks: 60/60 were rejected with `could not add parameter to <fn>`. The frozen executor matched a multiline parameter-list layout, while the formal fixtures used inline parameter declarations. In the recorded experiment the model attempted the tool in 120/120 HYBRID sessions, but attempt did not establish treatment delivery.

After the audit, the `+0.0583` remains a valid deployed-interface contrast between the frozen TEXT and HYBRID surfaces. It is not attributable to a functioning semantic `migrate_signature` intervention. Tool-surface context, rejection feedback, sampling, and model behavior are not separable in E5; we attribute the difference to none of them. The contribution is the change in permissible interpretation, not a causal explanation for the observed delta.

### 7.2 `set_effect`: partial alignment and a disciplined null

`set_effect` was mechanically functional. HYBRID recorded successful realization in 81/120 sessions, with 81 accepted and 0 rejected successful calls, all targeting the intended function. On mixed tasks, however, the semantic operation directly served OBL-001—the target effect transition—while constructor/state-entry OBL-002 and preservation OBL-003 still required other work. Coverage was therefore partial.

The P2/P3 frozen obligation analysis tested whether end-to-end scoring concealed a scoped benefit. It did not: `Delta_OBL001 = 0`, `Delta_OBL002 = 0`, `Delta_OBL003 = 0`, `Delta_uncovered = 0`, and `Psi = 0`, with permutation `p = 1`. OBL-002 was a shared bottleneck in both arms. These observed zero deltas provide no evidence that binary scoring masked an arm difference in the scorable population; they are not an equivalence proof.

This result is important precisely because it is negative. The treatment-validity framework is not an analysis strategy for manufacturing positive semantic-tool findings. A functioning but partially aligned tool yielded an interpretable bounded null, not a diluted positive or hidden near-success advantage.

### 7.3 `rename_entity`: aligned delivery and a bounded practical result

`rename_entity` passed the relevant delivery checks. HYBRID adoption was 120/120; recorded calls were 180 accepted and 0 rejected. TEXT and HYBRID both achieved 120/120 correctness across the 40-task pool, so correctness was at ceiling and offered no headroom for a treatment difference.

At equal ceiling correctness, the same-candidate, same-replicate paired comparison showed lower recorded interaction burden under HYBRID: median total-token difference `-10,799`, an authoritative 14.4% reduction relative to the TEXT median; median turns/tool calls `-2`; median checks `-1`; and median text writes `-1`. Latency and wall-clock runtime were not recorded and are not inferred.

This is what an interpretable positive result looks like after treatment-state validation: delivery, realization, and endpoint alignment are established, and the claim is restricted to the measured outcome and population. It does not bear on correctness beyond demonstrating no loss at ceiling, and it does not establish general cost or universal efficiency.

### 7.4 Additional exploratory boundaries

Static semantic-radius features did not explain the family heterogeneity: pooled and within-family correlations were weak, and sensitivity exclusions collapsed the apparent signal. Static semantic-radius moderation is therefore unsupported. C001 contained a verifier-path defect affecting nine sessions; excluding it left all confirmatory verdicts unchanged. The TV-32 diagnostic matched HYBRID correctness on that subset but was more interaction-intensive, so the current implementation did not support a low-cost semantic-observation claim.

---

## 8. Treatment-State Interpretation Framework (METHODOLOGICAL SYNTHESIS)

### 8.1 Necessary, not sufficient

Treatment-state validation and causal identification answer different questions. Fidelity asks whether the intended intervention could be and was delivered, and whether it aligns with the endpoint. Causal identification additionally requires the remaining design assumptions: valid randomization or assignment, controlled contrasts, appropriate estimands, no relevant interference, and correct analysis.

**Treatment fidelity is a necessary condition for affordance-level attribution, not a sufficient condition for causality.** Passing treatment-state validation does not itself prove causality; it establishes that affordance-level attribution is not already invalidated by treatment non-delivery.

### 8.2 Four treatment states

Treatment state should be assigned at the finest unit at which delivery or realization can vary—typically a tool invocation or session. Family-level labels summarize the dominant or analytically relevant state and do not imply homogeneous realization across every session. Thus `set_effect` can be mechanically deliverable at the family level while its non-adoption sessions occupy State B and its successfully realized, partially aligned sessions occupy State C.

**State A — Treatment not mechanically deliverable.** A canonical valid invocation fails or the intended semantic transition cannot be established. The observed arm contrast may describe deployed interfaces or harness/tool-surface exposure. It cannot be interpreted as a semantic-affordance treatment effect. E5 exemplar: `migrate_signature`.

**State B — Treatment deliverable but not realized.** Canonical fidelity passes, but the model does not successfully realize the operation in the observed session. The evidence supports statements about availability, exposure, or model/tool-use behavior. It does not support a claim that a realized semantic intervention caused the outcome. E5 contains session-level instances of this state within `set_effect`; it is included as a general state, not a separate family label.

**State C — Treatment deliverable and realized, but partially aligned.** The semantic transition occurs, but directly covers only a subset of task obligations. Claims may be made within the treatment's measured scope when the endpoint is aligned. Partial coverage does not license inference of a hidden positive effect. E5 exemplar: `set_effect`; all frozen obligation-level arm deltas were zero.

**State D — Treatment deliverable, realized, and aligned.** Canonical fidelity passes, realized treatment is observed, the intended transition occurs, and the treatment aligns with the evaluated obligation or outcome. Affordance-level interpretation becomes eligible, subject to all remaining identification assumptions. E5 exemplar: `rename_entity`; equal ceiling correctness accompanied lower recorded interaction burden.

### 8.3 Central interpretation table

| State | Mechanical fidelity | Realized treatment | Obligation alignment | What the arm contrast can mean | What it cannot mean | E5 exemplar | Observed result |
| --- | --- | --- | --- | --- | --- | --- | --- |
| A — not deliverable | FAIL | not established | not reachable | Deployed-interface or harness/tool-surface contrast | Semantic-affordance treatment effect | `migrate_signature` | `+0.0583` family contrast; canonical delivery rejected 60/60; non-attributable |
| B — deliverable, not realized | PASS | NO | potentially aligned but unapplied | Availability/exposure and model tool-use behavior | Effect of a realized semantic intervention | `set_effect` non-adoption sessions | Exposure without successful semantic realization |
| C — realized, partially aligned | PASS | YES | PARTIAL | Bounded result on covered obligations/endpoints | Hidden whole-task benefit from partial coverage | `set_effect` | All obligation deltas and `Psi` zero; shared OBL-002 bottleneck |
| D — realized and aligned | PASS | YES | PASS | Affordance-level interpretation becomes eligible, subject to the rest of the design | Causality from fidelity alone; generalization outside the measured pool | `rename_entity` | 120/120 vs 120/120 correctness; lower recorded interaction burden |

The standalone publication table is `PAPER1-V1-TREATMENT-STATE-TABLE.md`.

### 8.4 Mechanical validation protocol

The proposed operational protocol separates five layers: reference solvability; obligation alignment; treatment fidelity; realized treatment; and outcome-granularity alignment. It requires every canonical valid invocation to be accepted, perform the intended semantic transition, propagate required changes, preserve unrelated state, and converge with a canonical reference or verifier endpoint; it also requires deliberately invalid invocations to reject or fail closed. These are protocol requirements, not a claim that every bidirectional negative-control result was executed and frozen in E5. The E5 empirical audit reported only the probes and censuses supported by its recorded artifacts, including the 60 canonical valid `migrate_signature` failures. Model transcripts provide separate counts for exposure, attempts, acceptance, successful realization, rejection, and text fallback.

This framework is proposed for portability, but only demonstrated here in one ALVA experiment. Prospective validation on another program, model, and independently preregistered fidelity protocol remains open.

---

## 9. Implications

### 9.1 For agent-tool experiments

Arm-level outcome tables should be accompanied by a treatment-state table. Exposure and attempt should not be collapsed into treatment. A nonzero contrast with State A evidence is a deployed-interface result, not an affordance effect. State C calls for obligation-aligned endpoints rather than speculation about hidden gains. State D removes one invalidating failure mode but leaves the rest of causal identification intact.

### 9.2 For semantic coding interfaces

E5 does not establish general HYBRID superiority. TEXT remains the evidence-supported default mutation substrate in this testbed. Semantic operations should earn inclusion through mechanical fidelity, task alignment, realized use, and a measured benefit. The cleanest current evidence supports `rename_entity` as optional leverage on a ceiling-level pool; it does not support replacing text editing with semantic-only mutation.

### 9.3 For ALVA

ALVA is useful here as an experimental semantic control layer, not as evidence that a new programming language automatically improves agent correctness. The next engineering priority is reliable treatment delivery and auditability before interface expansion. No E5 result authorizes E6, a repaired-migrate experiment, compiler changes, or a general semantic-routing policy.

---

## 10. Threats to Validity and Limitations

**Confirmatory scope.** E5 used one model, one runtime, one harness, and ALVA-specific tasks. Forty tasks per family constrain family-level inference; nonsignificance is not equivalence. TEXT and HYBRID differed as complete interfaces, so E5 does not isolate tool schema from all surrounding context. Adoption was model-selected and adoption-success associations are non-causal.

**Post-confirmatory scope.** The treatment-state framework and family diagnostics were selected after the confirmatory result. Mechanical probes are outcome-independent, and P2/P0/static-feature inputs were frozen before their own computations, but the framework has not been prospectively preregistered. It is a methodological synthesis demonstrated on one program.

**Artifact limitations.** C001's path defect made nine observations unevaluable; exclusion sensitivities did not change verdicts. `migrate_signature` diagnoses the frozen broken executor, not a repaired tool. The `rename_entity` burden result occurs at a correctness ceiling. Static features are approximations, and latency was absent from the evidence schema.

**Alternative explanations.** E5 cannot separate rejection feedback, tool-surface context, sampling, and model behavior as explanations for the `migrate_signature` arm contrast. It does not use the null as evidence for the framework. The framework's value in this paper is interpretive discrimination: the same outcome table receives different permissible readings after delivery evidence is known.

---

## 11. Future Work (OPEN HYPOTHESES)

The most direct validation would preregister the treatment-state protocol prospectively on a second model or program. A functioning `migrate_signature` study could test whether structural coordination moderates benefit, but the frozen P7 decision is **B. NEW STUDY CURRENTLY UNDERPOWERED / TOO EXPENSIVE**; the proposed repaired-migrate study remains unauthorized. Other open questions include non-ceiling rename tasks, low-cost semantic observation, obligation-aware tools, dynamic exposure, larger repositories, and cross-language replication. None is presented as an E5 conclusion or initiated here.

---

## 12. Conclusion

A tool experiment can produce a numerical arm contrast even when its intended treatment was never delivered. Treatment-state validation therefore determines what that contrast is scientifically allowed to mean. In E5, validation separated a non-attributable treatment state, an interpretable null, and a bounded positive interaction-burden result within the same frozen experiment.

The scientific outcomes remain unchanged: no general HYBRID correctness advantage was confirmed (`Delta_app = +0.01944`, `p = 0.2163`, H1 FAIL); breadth failed; E6 remains unauthorized; and static semantic-radius support was absent. `migrate_signature` was rejected in 60/60 canonical delivery probes, so its `+0.0583` contrast is non-attributable to the affordance. `set_effect` remained null at every frozen obligation level. `rename_entity` preserved 120/120 correctness in both arms while reducing recorded interaction burden by a paired median 10,799 tokens, 14.4% relative to the TEXT median, within a correctness-ceiling ALVA pool.

We operationalize an established fidelity concept rather than invent it. Passing fidelity does not prove causality. It establishes the more basic condition that the intended treatment existed in the experiment strongly enough for affordance-level interpretation to begin. That protocol is demonstrated only within ALVA/E5; its portability remains to be tested.
