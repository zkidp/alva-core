# From Tool Availability to Treatment: A Treatment-Validity Audit of Semantic Editing Affordances for Coding Agents

**Paper 1 Draft V0 — ALVA / E5 synthesis.** Record `E5_P9_PAPER1_DRAFT_V0_01`.

**Status labels used throughout:** CONFIRMATORY (frozen preregistered E5 analysis); POST-CONFIRMATORY / EXPLORATORY (frozen analyses performed after the confirmatory verdicts on the same evidence); METHODOLOGICAL SYNTHESIS (protocol/framework documents written after E5; not preregistered before E5); OPEN HYPOTHESIS (requires new experiments; not evidence).

> **Reading note.** This draft is organized around treatment validity, not around the chronological sequence of ALVA studies. Study 1, Study 2, and E4 appear only as compressed background. Every quantitative claim below is traceable to a frozen artifact listed in the claim-evidence crosswalk (`PAPER1-CLAIM-EVIDENCE-CROSSWALK.csv`); no statistic, confidence interval, citation, or experimental detail is invented.

---

# Abstract

Agents are increasingly given semantic code-editing tools — operations that mutate a typed program's meaning directly rather than its text. Such tools are usually described as available treatments: if an agent is exposed to a tool and attempts to use it, researchers often interpret outcome differences as effects of the tool. We argue that this inference requires an additional empirical condition that is rarely checked: the treatment itself must be mechanically deliverable. Executor acceptance, the intended semantic transition, propagation to every affected site, preservation of unrelated state, and convergence with a canonical reference must all hold before an outcome difference can be attributed to the affordance.

We instantiate this argument in the ALVA experimental program with a confirmatory experiment (E5) comparing a raw text-editing arm (TEXT) with a hybrid arm (HYBRID) that adds three task-matched, optional semantic mutation tools (`rename_entity`, `set_effect`, `migrate_signature`). The frozen design used 168 formal tasks (120 applicable, 48 neutral) and 1,104 sessions on a single pinned model, runtime, and execution harness. The preregistered large correctness advantage did not materialize: the primary task-level difference was +0.019 (H1 FAIL, one-sided exact sign-flip p = 0.216), breadth FAIL, and the experiment is therefore not eligible for the planned downstream phase (E6 NOT AUTHORIZED). Neutral-task safety PASSed (correctness delta 0.000; 0/144 unexpected semantic adoptions).

The contribution of this paper is what happened after the null. A mechanical treatment-state audit of the three families — canonical-valid and canonical-invalid executor invocations on disposable fixture copies, realized-treatment censuses from frozen transcripts, and obligation-level re-scoring — decomposed the pooled null into three distinct treatment states. `rename_entity` was a functioning, aligned treatment: 120/120 PASS in both arms, 120/120 HYBRID adoptions, 180 accepted / 0 rejected calls, and at that correctness ceiling a paired median token reduction of 10,799 (14.4% relative to the TEXT median) with fewer turns, checks, and text writes. `set_effect` was a functioning but partially obligation-covering operation: obligation-level deltas between arms were exactly zero (Δ_OBL001 = Δ_OBL002 = Δ_OBL003 = 0, Ψ = 0, permutation p = 1), so binary task scoring did not mask a treatment effect; failures in both arms concentrated on a shared constructor/state-entry obligation (OBL-002). `migrate_signature` was a systematically non-functional treatment: 60/60 canonical invocations were rejected by the frozen executor (parameter-insertion defect), even though the model attempted the tool in 120/120 sessions; the family's largest observed task-level difference (+0.058) therefore cannot be attributed to the semantic affordance.

**Conclusion.** The E5 program did not confirm a general correctness benefit for semantic tools. It demonstrates a methodological point: exposure is not treatment, and treatment-state validation is a precondition for causal interpretation in agent semantic-tool experiments. A functioning, aligned semantic route (`rename_entity`) preserved ceiling correctness while lowering interaction burden — a bounded, correctness-ceiling result, not evidence of general superiority.

**Keywords:** agent tooling; treatment validity; treatment fidelity; semantic code editing; obligation-level scoring; experimental methodology.

---

# 1. Introduction

## 1.1 The problem: tool availability is not treatment

Contemporary coding agents operate inside harnesses that expose tools. A common design question is whether giving an agent a *semantic* tool — one that performs a meaningful program transformation, such as renaming an entity or changing a type signature — improves task outcomes relative to plain text editing. The natural experiment compares a text-only interface with a hybrid interface that adds the semantic tools.

Such experiments contain a hidden assumption. When the hybrid arm does better (or worse, or no differently), the researcher wants to attribute the difference to the semantic affordance: the model used the tool, the tool performed the intended program transformation, and the transformation is what changed the outcome. Each link in that chain is an empirical claim. In E5, all three links failed to hold in at least one arm-family combination, in instructive and different ways:

- the model attempted the tool but the executor rejected it (`migrate_signature`);
- the model used a working tool that covered only part of the task's obligations (`set_effect`);
- the model used a working, fully aligned tool — the only case in which an outcome claim about the affordance is clean (`rename_entity`).

The methodological claim of this paper is narrow and, we argue, important: **experimental interpretation requires validating that the treatment itself was mechanically deliverable.** We provide (a) an executable operationalization of treatment fidelity for agent semantic-tool experiments (five separable layers and a bidirectional executor gate), and (b) a completed worked example — the E5 experiment and its post-confirmatory audit — in which the treatment-state audit changed how the same numerical results must be read.

## 1.2 Why this is not "just benchmark validity" or "just tool reliability"

The agent literature already checks, in different places, that tasks and tests are valid, that models invoke tools reliably, and that harnesses vary in consequential ways (Section 3). It does not, in any work this audit could verify, mechanically validate the *treatment tool itself* as an experimental condition: canonical valid invocations must succeed, canonical invalid invocations must fail closed, and realized treatment must be counted separately from exposure and attempt. E5's migrate arm is the demonstration that this layer matters: by every model-side metric the tool was adopted (attempted in 120/120 sessions), yet mechanically it never worked. A benchmark-validity audit or a tool-reliability census would have classified the arm differently from a treatment-fidelity audit, and the paper's family-level interpretation hinges on the difference.

## 1.3 Contributions

**Primary methodological contribution (METHODOLOGICAL SYNTHESIS).** Tool exposure is not treatment: a semantic affordance must be mechanically validated (executor acceptance, intended transition, propagation, preservation, convergence), aligned to task obligations, and shown to be realized during execution before outcome differences are attributed to it. We provide the P4 five-layer protocol and bidirectional fidelity rule as an executable form of this requirement.

**Completed demonstration (POST-CONFIRMATORY / EXPLORATORY).** E5's three semantic families instantiate three distinct treatment states — functioning/aligned (`rename_entity`), functioning/partial-coverage (`set_effect`), systematically non-functional (`migrate_signature`) — and the family with the largest observed task-level difference (+0.058) is exactly the family whose affordance was never delivered.

**Bounded secondary result (POST-CONFIRMATORY / EXPLORATORY).** On correctness-ceiling `rename_entity` tasks, the functioning semantic route reduced paired interaction burden without correctness loss (median paired tokens −10,799; 14.4% relative reduction; fewer turns, checks, and text writes). This is a ceiling-level efficiency result, not general semantic superiority.

**Disciplined negative-result evidence (CONFIRMATORY + POST-CONFIRMATORY).** The preregistered large correctness advantage failed (H1 FAIL, breadth FAIL). Finer-grained obligation-level scoring did not rescue the HYBRID hypothesis: all obligation-level deltas in `set_effect` were exactly zero. The negative result is used as evidence of disciplined analysis rather than hidden as a null.

---

# 2. Related Work

Related work is treated in detail in the P8 audit (`P8-RELATED-WORK-MATRIX.*`, `P8-RELATED-WORK-DRAFT.md`, `P8-NOVELTY-BOUNDARY.md`). We compress it here into the four categories that frame our increment. All cited works were verified by retrieval; identifiers appear in the citation map (`PAPER1-CITATION-MAP.md`).

## 2.1 Task-side validity (what we build on, and the boundary)

Functional-correctness evaluation (Chen et al., 2021), real-repository execution evaluation (Jimenez et al., 2024), contamination measurement (Sainz et al., 2023; Xu et al., 2024) established that benchmark results depend on task solvability, test validity, environment executability, and leakage isolation. E5 shares these concerns and added hidden-verifier qualification and per-session verifier evidence. **Boundary:** task-side validity audits the benchmark; it does not audit the semantic tool offered to the model. E5 shows a pool of individually valid tasks (all 216 candidates qualified; 216 PASS / 0 HOLD at preselection) coexisting with a systematically broken treatment executor.

## 2.2 Model-side tool reliability (what we build on, and the boundary)

Tool learning and invocation research (Schick et al., 2023; Patil et al., 2023; Qin et al., 2024; Chen et al., 2024; Wang et al., 2024; Yao et al., 2025; survey by Qin et al., 2023) measures whether models select, invoke, and reason with tools correctly. E5's adoption census operates at this level too. **Boundary:** invocation accuracy is a model capability; executor semantics are a harness property. In E5 the model's migrate_signature recognition was effectively perfect (attempted 120/120 sessions, median first attempt at turn 5) while the executor's canonical operation failed 60/60 times. Model-side metrics alone would mislabel this as adoption failure.

## 2.3 Harness / interface effects (what we build on, and the boundary)

ReAct (Yao et al., 2023), AgentBench (Liu et al., 2024), AI Agents That Matter (Kapoor et al., 2024), and the Scaffold Effect (Vats, 2026) established that interfaces and harnesses are consequential and must be controlled and reported. E5 froze the harness, runtime, prompts, and tool surfaces before execution. **Boundary:** harness-variance work compares harnesses; E5 audits a tool *inside* a single frozen harness. The two are complementary: control the harness, then validate the tools within it.

## 2.4 Experimenter-side treatment fidelity (the conceptual antecedent)

Clinical and behavioral intervention science treats treatment fidelity as a precondition for outcome interpretation (Borrelli, 2011; Gresham, 2009): the intervention must be delivered as designed, and delivery must be assessed and monitored. **Boundary:** this literature is conceptual and human-delivered; it does not provide executable gates for a program-transforming executor. ALVA's contribution is the operationalization — bidirectional mechanical checks plus a realized-treatment census — not the invention of the concept. This placement is deliberate: we claim an incremental methodological contribution, not conceptual novelty.

---

# 3. Experimental Trajectory (compressed)

E5 is the fourth empirical step of the ALVA program. The earlier steps are reported only to explain why E5 was run; they are not the paper's results.

## 3.1 Study 1 — TEXT vs FULL structured mutation

**Question:** does replacing raw text editing with structured mutation operations improve correctness? **Result:** FULL mutation was feasible; there was no stable correctness advantage over TEXT; interaction cost was consistently higher. **Implication:** structured mutation alone is not a correctness win.

## 3.2 Study 2 — LOW vs HIGH operation granularity

**Question:** does richer, task-matched operation granularity reduce structured-overhead cost? **Result:** favorable point estimates but preregistered tests non-significant and below the smallest effect size of interest; heterogeneity was large. **Implication:** granularity is not a stable primary explanation of overhead.

## 3.3 Study 3 / E4 — interface-architecture tournament

**Design:** TEXT / TEXT+VERIFY / HYBRID / FULL tournament on a small task set. **Result:** correctness TEXT 12/24, TEXT+VERIFY 12/24, HYBRID 15/24, FULL 15/24; the net HYBRID/FULL differences relative to TEXT came entirely from two `set_effect` tasks. **Implication:** no general superiority; text for generality, semantic operations for possible leverage; require a fresh, independently authored confirmation with a prespecified large effect. E5 is that confirmation.

---

# 4. E5 Design

E5 is the preregistered confirmatory experiment (frozen before execution; "preregistered" here refers to the frozen E5 design, not to the post-confirmatory fidelity protocol, which was authored after E5 and is labeled METHODOLOGICAL SYNTHESIS throughout).

## 4.1 Research question

> Do task-matched semantic affordances provide a reproducible incremental benefit over text editing on independently authored tasks?

TEXT remains the general default mutation substrate; HYBRID adds optional, task-matched semantic tools; the hidden verifier defines correctness in both arms.

## 4.2 Population and arms

| Quantity | Value |
| --- | ---: |
| Candidate pool | 216 independently authored tasks (qualification: 216 PASS / 0 HOLD) |
| Formal tasks | 168 (120 applicable + 48 neutral) |
| Applicable families | `set_effect` (40), `rename_entity` (40), `migrate_signature` (40) |
| Replicates | 3 per task per arm |
| TEXT sessions | 168 × 3 = 504 |
| HYBRID sessions | 168 × 3 = 504 |
| TV diagnostic (TV-32) | 32 × 3 = 96 |
| Total | 1,104 |

Arms: TEXT (raw text editing; project check/build feedback; no semantic mutation tools); HYBRID (all TEXT capabilities plus optional `set_effect`, `rename_entity`, `migrate_signature`); TV (diagnostic control with semantic inspection/verification tooling and no semantic mutation affordance). Selection of the 168 formal tasks, the TV-32 membership, and the deterministic balanced-block schedule were frozen under a secret-seed commitment before execution.

## 4.3 Frozen execution configuration

| Item | Frozen value |
| --- | --- |
| Model | `gpt-5.6-luna` (OpenAI Responses API / LunaRelay) |
| Reasoning / max output | high / 16,384 |
| Max tool dispatch | 30 (harness-local; not on the API wire) |
| Runtime | pinned ALVA binary SHA-256 `eeb8d437…` (0.14.1-preview.2), Ubuntu 22.04 host |
| Prompts / tool schemas | frozen registries; model-visible payload contains only the task statement, obligation set, workspace root, and verifier note (design metadata removed in SUPERSEDING-01) |
| Verifier | frozen per-candidate hidden verifier |
| Evidence | per-session isolated workspace; per-session evidence directory; result index SHA-256 `8d65809d…` |

## 4.4 Confirmatory gates (frozen)

Task score `S(t,a) = PASS count over 3 replicates / 3`; the task is the inferential unit. **H1 PASS** requires `Δ_app ≥ +0.15` over the 120 applicable tasks, one-sided exact task-level sign-flip p < 0.05, and weak-null size validation PASS. **Breadth PASS** requires ≥ 2 families with family-level Δ ≥ +0.10 and none below −0.10. **Neutral safety PASS** requires `Δ_neutral ≥ −0.10` (48 neutral tasks) and unexpected HYBRID semantic adoption ≤ 10% (≤ 14/144 sessions).

## 4.5 Execution integrity (CONFIRMATORY, artifact)

1,104/1,104 scheduled positions were processed; 1,102 sessions were evaluated on first attempt; two objective provider/transport failures (C154-TEXT-R3 SSL timeout; C032-HYBRID-R2 HTTP 500) with no evaluated observation received exactly one explicit recovery attempt each with identical frozen bindings, yielding 1,104 evaluated observations. Final integrity validation PASSed with 0 missing evidence, identity mismatch, arm violation, duplicate, overwrite, or fingerprint drift; frozen inputs were not modified by execution.

---

# 5. Confirmatory Results (CONFIRMATORY)

All confirmatory numbers below come from the frozen final result index and the frozen analysis; verdicts H1 = FAIL, BREADTH = FAIL, E6 NOT ELIGIBLE are unchanged by any reported sensitivity.

## 5.1 Raw session-level outcomes (descriptive)

| Arm | PASS | Total | Rate |
| --- | ---: | ---: | ---: |
| TEXT | 394 | 504 | 78.17% |
| HYBRID | 401 | 504 | 79.56% |
| TV | 80 | 96 | 83.33% |
| Overall | 875 | 1,104 | 79.26% |

The raw pooled session difference (+1.39 pp) is descriptive and is not the primary estimand.

## 5.2 Primary analysis (120 applicable tasks)

| Metric | Value |
| --- | ---: |
| TEXT mean task score | 0.6944 |
| HYBRID mean task score | 0.7139 |
| Δ_app | **+0.0194** |
| HYBRID-better / tie / TEXT-better | 18 / 88 / 14 |
| Exact one-sided sign-flip p | 0.2163 |
| Weak-null size validation | PASS |
| **H1** | **FAIL** (both the practical and statistical criteria) |

The D0 sensitivity removing the unevaluable C001 task (119 applicable tasks) changes Δ_app to +0.01961 and leaves the exact p unchanged (C001's task-level d = 0); H1 remains FAIL. No sensitivity replaces the frozen primary result.

## 5.3 Breadth (CONFIRMATORY)

| Family | N | Mean TEXT | Mean HYBRID | Δ | H / tie / T |
| --- | ---: | ---: | ---: | ---: | ---: |
| set_effect | 40 | 0.3917 | 0.3917 | 0.0000 | 5 / 30 / 5 |
| rename_entity | 40 | 1.0000 | 1.0000 | 0.0000 | 0 / 40 / 0 |
| migrate_signature | 40 | 0.6917 | 0.7500 | **+0.0583** | 13 / 18 / 9 |

**BREADTH = FAIL** (no family reached +0.10; none fell below −0.10). The only nonzero family is migrate_signature, whose treatment-state status is examined in Section 6.

## 5.4 Neutral safety (CONFIRMATORY)

`Δ_neutral = 0.0000` (PASS, threshold ≥ −0.10); unexpected semantic adoption 0/144 HYBRID neutral sessions (PASS, threshold ≤ 14/144).

## 5.5 E6 eligibility (CONFIRMATORY)

`E6_ELIGIBLE = H1_PASS ∧ BREADTH_PASS ∧ NEUTRAL_SAFETY_PASS = FAIL`; the downstream phase remains NOT AUTHORIZED.

## 5.6 What the confirmatory null does and does not establish

It establishes that, on this frozen task pool, model, runtime, and interface definitions, adding the three optional semantic tools did not produce the preregistered large general correctness gain. It does **not** establish that semantic tools are useless, that TEXT is superior, or that finer-grained outcome measurement would have shown the same null — the latter is the subject of the post-confirmatory obligation-level analysis (Section 6.2), which found that it did.

---

# 6. Family-Level Treatment-State Analysis (POST-CONFIRMATORY / EXPLORATORY)

This section is the paper's methodological core. It applies the treatment chain — **exposure → attempt → executor acceptance → intended semantic transition → obligation alignment → outcome → interaction burden** — to each family, using (i) mechanical executor diagnostics on disposable fixture copies (canonical-valid and canonical-invalid invocations), (ii) realized-treatment censuses from the frozen transcripts, and (iii) obligation-level re-scoring of the frozen verifier predicates. Nothing in this section modifies or re-litigates the confirmatory verdicts.

## 6.1 The treatment-state matrix

| Chain node | rename_entity | set_effect | migrate_signature |
| --- | --- | --- | --- |
| Exposure | yes (tool present in HYBRID) | yes | yes |
| Attempt | 120/120 HYBRID sessions | 81/120 sessions with ≥1 ok call | 120/120 sessions attempted |
| Executor acceptance | 180 ok / 0 rejected | 81 ok / 0 rejected | 6 ok / 329 rejected in live runs; **0 ok / 60 rejected** in canonical reproduction |
| Intended semantic transition | delivered | delivered when adopted | **not delivered** (systematic executor defect) |
| Obligation alignment | complete for the mutation work | partial (serves OBL-001 only; 1/3 coverage on mixed floor tasks) | intended but unrealized |
| Outcome | ceiling 120/120 both arms; d = 0 | end-to-end d = 0; obligation deltas all 0 | family d = +0.0583, causally uninterpretable |
| Interaction burden | HYBRID lower (median paired tokens −10,799; 14.4%) | no clear arm advantage | HYBRID costlier |

The three rows are three different answers to the question "did the semantic affordance function as a treatment?" Only the first row supports an outcome claim about the affordance.

## 6.2 set_effect: a functioning operation with partial obligation coverage and an obligation-level null (POST-CONFIRMATORY / EXPLORATORY)

**Executor state.** `set_effect` was mechanically functional and adopted in 81/120 HYBRID sessions (67.5% adoption): 81 accepted / 0 rejected calls, all targeting the correct function; canonical postconditions hold on disposable copies (P4/P5).

**Coverage boundary.** On the mixed-stratum floor tasks, the affordance directly satisfies only OBL-001 (the target transition's effect). OBL-002 (constructor/state-entry) and OBL-003 (preservation) require additional text work; coverage fraction is 1/3 on those tasks. This is a construct description, not a tested moderator.

**End-to-end outcome.** Task-level d = 0 (5 HYBRID-better / 30 tie / 5 TEXT-better). Adoption is strongly associated with success descriptively (adopted PASS 45/81 = 55.6% vs non-adopted 2/39 = 5.1%), but adoption is endogenous and this association is not causal evidence for the affordance.

**Obligation-level analysis.** The frozen P2 protocol scored verifier predicates by obligation on the 39 scorable tasks (C001 excluded as unscorable; its operative verifier was defective). Results: Δ_OBL001 = 0.0, Δ_OBL002 = 0.0, Δ_OBL003 = 0.0, Δ_uncovered = 0.0, Ψ = 0.0, with permutation p = 1.0 in the main and both sensitivity populations. Absolute OBL-002 pass rates were near-identical across arms (TEXT 47/83 = 56.6%; HYBRID 47/82 = 57.3% at session level; a non-significant comparison is not evidence of equality). Zero tasks that were tied under binary scoring became discriminative at obligation level; 71 sessions that failed end-to-end still carried obligation-level information (≥1 PASS and ≥1 FAIL predicate).

**Interpretation (used positively).** The obligation-level negative result is evidence of disciplined analysis: the finer-grained rescoring that *could* have rescued the HYBRID hypothesis did not. There is no evidence that binary scoring masked a positive set_effect treatment effect. The systematic near-miss pattern — adopted-but-failing sessions fail OBL-002 only (34/36), and TEXT failures concentrate on the same obligation (36 OBL-002-only failures plus 37 project-check failures with no predicate signal) — identifies a shared task-construct bottleneck (constructor/state-entry boolean requirement) rather than an arm effect.

## 6.3 migrate_signature: a systematically non-functional treatment (POST-CONFIRMATORY / EXPLORATORY; MECHANICAL REPRODUCTION)

**Executor state.** Mechanical reproduction on disposable copies of all 40 formal tasks, with canonical invocation arguments derived from the frozen TEXT references only (no model, no trajectory, no outcome information): 60 planned canonical invocations, **0 accepted, 60 rejected**, all with `could not add parameter to <fn>`. Root cause in the frozen executor: the parameter-insertion path matches a multi-line `(params\n …)` layout while every formal fixture declares parameters inline (`(params (param item Job))`). Verdict: `SYSTEMATIC_EXECUTOR_DEFECT`.

**Live-run census.** The model attempted `migrate_signature` in 120/120 HYBRID sessions (median first attempt at turn 5). Of 335 dispatched calls, 6 were `ok` (1.8%) and 329 were rejected (98.2%); only 5 sessions achieved ≥1 ok call. The 6 ok calls occurred only where the trajectory had already produced a text layout the executor could handle. Affordance recognition was therefore complete; delivery was not.

**Outcome consequence.** The family's task-level HYBRID advantage (+0.0583; 13 HYBRID-better / 18 tie / 9 TEXT-better) is the largest family-level directional signal in E5 — and it is exactly the family whose treatment was never delivered. The observed contrast remains valid as a *deployed-interface* comparison (TEXT vs HYBRID-as-deployed), but it cannot be attributed to successful semantic adoption. Candidate explanations that cannot be separated in this frozen design include prompt/tool-surface context effects, attempt-and-reject feedback, and sampling noise. C152/C153 are the only two 0→3 tasks in the family; excluding them reduces the family Δ from +0.0583 to +0.0088, and static features do not make them structurally unique.

**Why the framework is justified by this failure (addressed explicitly for Reviewer B).** A single broken executor does not by itself prove a general framework; the framework's warrant is that the audit changed the interpretation of a completed, high-integrity experiment (Section 9.2). The migrate finding is one of three treatment states observed under one frozen harness; its role in the paper is cautionary and methodological, and the framework is presented as a synthesis demonstrated on one program, not as a tested theory.

## 6.4 rename_entity: a functioning, aligned treatment at the correctness ceiling (POST-CONFIRMATORY / EXPLORATORY)

**Executor state.** `rename_entity` satisfied the acceptance postconditions: 180 ok / 0 rejected calls; 120/120 HYBRID sessions adopted, median first ok adoption at turn 5.

**Correctness.** Ceiling in both arms: TEXT 120/120, HYBRID 120/120 (40/40 tasks at S = 1.0). The zero correctness difference means the semantic route did not hurt correctness; it also means there was no correctness headroom in which an advantage could appear.

**Interaction burden (exact paired comparison, same candidate and replicate; HYBRID − TEXT).**

| Metric | Median paired difference | Pairs favoring HYBRID |
| --- | ---: | ---: |
| Total tokens | −10,799 | 68.3% |
| Reasoning tokens | −319.5 | 74.2% |
| Turns | −2.0 | 63.3% |
| Tool calls | −2.0 | 63.3% |
| Checks | −1.0 | 61.7% |
| Text writes | −1.0 | 100% |

The authoritative relative reduction is **14.4%** (HYBRID median 44,631.5 vs TEXT median 52,159.5 total tokens). An earlier obsolete ~20.7% figure is not used anywhere in this paper.

**Interpretation boundary.** This is evidence that a functioning, aligned semantic route can reduce interaction burden without correctness loss on correctness-ceiling rename tasks. It is not evidence that semantic mutation is generally cheaper, and it does not generalize beyond this ceiling-level rename pool. Efficiency is a secondary, descriptive outcome; it is not a confirmatory gate.

## 6.5 Static semantic-radius moderation is not supported (POST-CONFIRMATORY / EXPLORATORY)

An outcome-blind static feature set (12 features; no composite semantic-radius score defined) was frozen before any outcome join. Pooled Spearman correlations between radius features and task-level d(t) were weak (≤ 0.10) and non-significant; within-family correlations ≤ 0.11. Coverage/obligation-burden features showed no within-family signal (|ρ| ≤ 0.05). In the family-adjusted model only call-site count reached p = 0.033, and it did not survive sensitivities. Excluding the mechanically unavailable migrate family collapses radius and coverage associations to ~0; excluding C152/C153 reduces the pooled signal to near zero. **Static semantic-radius moderation is not supported by E5**; the radius hypothesis is untestable in the one nonzero family until a functioning migrate treatment exists under a new protocol (OPEN HYPOTHESIS).

## 6.6 TV-32 diagnostic (POST-CONFIRMATORY / EXPLORATORY)

On the frozen TV-32 subset, TV matched HYBRID on correctness (80/96 each vs TEXT 77/96) but was the most expensive arm (median 70,009 tokens vs 57,953 TEXT / 58,700 HYBRID including the unevaluable C001 sessions; with C001 excluded, 66,196 vs 56,565 / 55,842). The permitted hypothesis — low-cost semantic observation may capture useful structural information without mutation — is **not supported as stated**, because the current TV implementation is not low-cost. No claim that semantic observation outperforms semantic mutation is made.

## 6.7 C001 verifier defect and sensitivities (POST-CONFIRMATORY / EXPLORATORY)

C001's operative verifier pinned ALVA to a nonexistent host path; all nine C001 formal sessions (3 TEXT + 3 HYBRID + 3 TV) were unevaluable (`CONCRETE_REFERENCE_VERIFIER_DEFECT`). Sensitivities excluding C001 leave every confirmatory verdict unchanged (Section 5.2; TV32 in Section 6.6). A secondary verifier-quality caveat applies to the C028–C051 operative verifiers (a path-string fallback when no native binary is produced); the recorded formal floor outcomes are not explained by that fallback, but live verifier replays in binary-less environments are not semantic (METHODOLOGICAL CAVEAT; see Section 9.3).

---

# 7. The Tool Treatment-Fidelity Framework (METHODOLOGICAL SYNTHESIS)

## 7.1 Five separable layers

Before any model experiment evaluates a semantic-tool treatment, an evaluation should separate and validate:

1. **Reference solvability** — a canonical reference solution passes the verifier and the fixture fails for the intended reason.
2. **Obligation alignment** — the obligation set, the verifier predicates, and both references map one-to-one, with targeted wrong variants failing only their target obligation.
3. **Treatment fidelity** — the executor performs the intended semantic operation (definition + propagation + preservation + convergence).
4. **Realized treatment** — during agent execution, the treatment is attempted, accepted, and applied (not merely advertised).
5. **Outcome-granularity alignment** — end-to-end binary scoring and obligation-level scoring are both reported, so a near-zero end-to-end difference cannot hide a treatment effect on a covered obligation (or vice versa).

## 7.2 Bidirectional fidelity rule

For every canonical **valid** invocation: accepted; intended semantic state transition occurs; required propagation occurs; unrelated state is unchanged; the resulting workspace converges with the canonical reference (equal semantic AIR hash or verifier PASS on a disposable copy). For deliberately **invalid** invocations (wrong target, type-incompatible parameter, impossible or out-of-domain transformation): the executor must **reject or fail closed**. A tool that returns success for every invocation fails the protocol. Required evidence per family: canonical valid invocation log (100% accepted with all postconditions satisfied on every formal fixture), invalid-invocation log (every invalid case rejected with explicit error), determinism across three disposable-copy repetitions, and a realized-treatment census in agent transcripts (attempts, acceptances, rejections, and silent text fallbacks counted separately).

## 7.3 How the framework reads E5

| Requirement | rename_entity | set_effect | migrate_signature |
| --- | --- | --- | --- |
| Reference solvability | PASS | PASS (C028–C051 construct-valid; C001 verifier defect) | PASS (fixture/reference valid) |
| Obligation alignment | PASS | PASS (WV1 F/P/P; WV2 P/F/P) | PASS in design |
| Treatment fidelity (executor) | PASS | PASS (when adopted) | **FAIL (60/60 canonical rejected)** |
| Realized treatment | 120/120 sessions | 81/120 sessions | attempted 120/120, realized in 5 sessions |
| Outcome granularity | end-to-end + paired burden | end-to-end + obligation-level | end-to-end only (affordance unavailable) |

## 7.4 Relationship to preregistration (explicit statement)

The E5 confirmatory experiment was frozen before execution, including hypotheses, gates, schedule, model, prompts, and tool surfaces. The P2 obligation protocol and P4 fidelity framework were authored **after** the confirmatory verdicts as post-confirmatory methodological documents; they were frozen before their own computations but were not part of the E5 preregistration. This paper does not claim otherwise.

---

# 8. Implications

## 8.1 For designers of agent semantic-tool experiments

Report a treatment-state table alongside arm-level outcomes (exposure, attempt, acceptance, transition, obligation alignment, realized treatment). When an arm-level difference is nonzero, state which chain links are verified; when the treatment link fails, mark the difference causally uninterpretable rather than reporting it as an affordance effect.

## 8.2 For semantic code-editing interface design

E5 does not upgrade HYBRID to a confirmed general winner over TEXT; TEXT remains the evidence-supported general default in this testbed. The conditions under which a semantic tool earns its place are empirical and appear to include: the tool functions (executor fidelity), covers the task's obligations (alignment), is actually adopted without rejection (realized treatment), and reduces burden at equal or better correctness (rename_entity pattern). Nothing in E5 shows that a partially covering tool (set_effect) or a non-functional tool (migrate) confers benefit; the set_effect case shows the tool can be entirely neutral even when adopted.

## 8.3 For the ALVA architecture

Current principle: TEXT by default; expose semantic operations as validated, task-matched leverage. Future directions — dynamic affordance exposure/routing, semantic opportunity detection, propagation-aware and invariant-preserving mutation, obligation-aware tool design, large-repository and cross-language scaling — remain OPEN HYPOTHESES; E5 does not test them.

---

# 9. Threats to Validity and Limitations

## 9.1 Confirmatory-experiment threats (CONFIRMATORY scope)

- **Interface conflation.** TEXT and HYBRID necessarily differ in tool surface and prompt; the measured effect is for the complete interface, not an isolated tool-schema effect.
- **Endogenous adoption.** Adoption is chosen by the model; adoption→success associations are descriptive, not causal.
- **Statistical scope.** The task is the inferential unit; 40 tasks per family limit family-level inference; nonsignificance is not equivalence.
- **External scope.** ALVA is an experimental typed testbed; one model; formal tasks are not large real-repository benchmarks; no direct generalization to Python/Rust/Java/TypeScript or repository-scale settings is claimed.
- **Missing measurements.** Per-call latency/wall-clock time and model reasoning text are unavailable in the frozen evidence schema and are not estimated.

## 9.2 Post-confirmatory-audit threats (EXPLORATORY scope)

- The fidelity protocol and obligation protocol were authored post-confirmatory and are demonstrated on one experimental program (ALVA E5). Independent preregistration is future work.
- The migrate diagnosis covers the frozen executor implementation, not a repaired tool; no claim about a functioning migrate treatment is possible.
- The rename efficiency result is restricted to correctness-ceiling tasks; there is no evidence about efficiency when correctness headroom exists.
- Static features are textual approximations computed from fixture/reference diffs, not full ALVA semantic analyses; cross-module propagation radius is constant (zero) in this pool.

## 9.3 Artifact-quality caveats (METHODOLOGICAL, reported for transparency)

- C001: nine formal sessions unevaluable (verifier path defect); all verdicts unchanged under exclusion.
- C028–C051 verifiers: a hard-coded path-string fallback applies when no native binary is produced; recorded formal floor outcomes show real predicate markers and are not explained by the fallback, but replay in binary-less environments is not semantic. Verifier re-implementation would require separate authorization and is out of scope.
- The confirmatory experiment ran as a deployed-interface comparison; the treatment-state decomposition is an audit of that deployment, not a claim that the deployed interface was the intended one for migrate_signature.

## 9.4 The strongest alternative explanations (addressed in Section 10.4 and P10)

- Pooled null could reflect genuinely absent effect, weak statistical power at +0.15 SESOI, or task population too easy/hard; E5 measured the boundary more precisely but cannot certify equivalence.
- Family-level heterogeneity could reflect task difficulty or sampling rather than treatment state; the treatment-state audit narrows but cannot eliminate this for migrate (whose contrast is uninterpretable) or set_effect (whose contrast is zero).
- The rename efficiency signal could be an artifact of ceiling-level tasks or of success-conditioned cost summaries; the paired same-replicate design and the 0-write pattern mitigate, but generalization remains untested.

---

# 10. Future Work (OPEN HYPOTHESES)

1. **Functional migrate_signature interaction study.** The P7 design (matched LOW/HIGH coordination variants, TEXT-only admission calibration, bidirectional fidelity gate, interaction estimand Γ) was fully specified, and its power simulation concluded that at plausible interaction magnitudes (δ = 0.10) power stays below 0.8 across the grid; reaching ≥0.8 requires ≈48 matched problems × 6 replicates × δ = 0.20 (1,152 formal sessions at E5-scale cost). P7 decision: **B. NEW STUDY CURRENTLY UNDERPOWERED / TOO EXPENSIVE**; the study is NOT AUTHORIZED and is not executed in this paper. The hypothesis — a mechanically functional migrate treatment shows benefit growing with structural coordination burden — remains open.
2. **Independent preregistration of the fidelity protocol** (P4) on a second model/program before claiming framework-level generality.
3. **Low-cost semantic observation (TV-style).** The TV-32 result does not support low-cost status for the current TV implementation; a redesigned low-cost semantic inspection tool is an open design question.
4. **Obligation-aware tools.** Set_effect's OBL-002 bottleneck suggests tool designs that expose or cover constructor/state-entry obligations; no evidence yet on their effect.
5. **Cross-language and large-repository replication** of the treatment-state framework.

---

# 11. Conclusion

E5 is a completed, high-integrity confirmatory experiment whose preregistered large correctness advantage for hybrid semantic tooling was not confirmed. The paper's contribution is not that null, nor the small positive direction in one family, but what a treatment-state audit does with them:

1. **No large general HYBRID correctness advantage was confirmed** (Δ_app = +0.0194, p = 0.2163; H1 FAIL; breadth FAIL).
2. **Static semantic-radius moderation was not supported**; the observable heterogeneity is better described by whether the semantic interface worked.
3. **migrate_signature treatment fidelity was compromised by a systematic executor defect** (60/60 canonical invocations rejected), so its family-level positive delta cannot be attributed to the semantic affordance.
4. **rename_entity provides the cleanest positive secondary result**: same ceiling correctness, lower paired interaction burden (median −10,799 tokens; 14.4%).
5. **Treatment fidelity — not static radius — became the main interpretive boundary** for understanding family-level heterogeneity in E5 (wording follows the D0 reconciliation: an interpretive boundary, not a proven mechanism, since reliability was not randomized).

The obligation-level negative result is reported as evidence of disciplined analysis: finer-grained rescoring did not rescue the HYBRID hypothesis. Tool exposure is not treatment; E5 shows what happens when an experiment verifies that claim instead of assuming it.
