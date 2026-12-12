# E5 Formal Experiment Report

## Fresh Preregistered Validation of TEXT vs HYBRID Semantic Affordances in ALVA

> Status: **FINAL** (evidence accepted; confirmatory analysis computed from the final authoritative index per frozen preregistration)
>
> Scope marker: this report is read/tabulate/analyze only. No frozen experiment input was modified, no model was re-run, and no CLOSED qualification / pre-selection / harness stage was reopened.

**Subtitle facts:** 168 formal tasks · 1104 formal sessions · 120 applicable + 48 neutral tasks · TEXT / HYBRID primary comparison · frozen TV diagnostic arm (32 tasks) · model `gpt-5.6-luna` · final execution evidence accepted and closed.

**Canonical anchors used throughout**

| Anchor | Value |
|---|---|
| Repo | `alva-research-private`, branch `codex/e5-preselection-mixed-package-correction-02` |
| Repo HEAD at execution | `f6fe8f2d97f6a3a3aefc1948130ba31d65824728` (worktree clean) |
| Selection input | `864dd520b42c5952fc00cda7a3488e6ea27ff1ba` |
| Selection freeze | `72707954e91ab010df079b7c0196924b0e33bd68` |
| Final result index | `/srv/alva/evidence/e5-formal/E5-FORMAL-RESULT-INDEX.json` (`8d65809d4c5a6520d1b3b1f57946d9c91c432dc23b523823b9bbf476a55b7977`) |
| Post-run evidence package | `/srv/alva/evidence/e5-formal/E5-POST-RUN-EVIDENCE-PACKAGE-01.json` (`358d9a296e4bfc26209da2798264342745386c2e17eaae9e00093525bc304895`) |
| Integrity validator | `/srv/alva/evidence/e5-formal/E5-POST-RUN-INTEGRITY-01.json` (`298bc15950e439b2c9810a70a23bf8cea8e31a0b93f8e6c444b6eab58efff43f`, status PASS) |
| Confirmatory analysis | `/srv/alva/evidence/e5-formal/report/E5-CONFIRMATORY-ANALYSIS.json` |

---

## 1. Executive Summary

E5 is the fresh, independently authored confirmation of the TEXT vs HYBRID shortlist produced by the ALVA interface-architecture study chain. A pool of 216 independently authored ALVA tasks was built, qualified, and pre-selected under a secret-seed commitment; 168 formal tasks (120 applicable across three semantic affordance families and 48 neutral) were admitted and executed under a frozen deterministic schedule as 1104 sessions (504 TEXT, 504 HYBRID, 96 TV diagnostic).

Execution was sequential on a single frozen runtime and model identity (`gpt-5.6-luna` via the OpenAI Responses API / LunaRelay), with per-session isolated workspaces, frozen prompts and tool surfaces, and hidden-verifier outcome measurement. The run completed 1104/1104 scheduled positions; 1102 sessions were evaluated on the first attempt and 2 objective provider/transport failures (no evaluated observation) were recovered by exactly one explicit post-run recovery attempt each, yielding 1104 evaluated observations with full provenance.

Final integrity validation PASSed (1104 scheduled = 1104 evaluated; 0 missing evidence / identity mismatch / arm violation / duplicate / fingerprint drift / overwrite). The post-run reviewer disposition is `E5 Formal Execution Evidence = ACCEPTED / PASS / CLOSED`, which authorizes the preregistered confirmatory analysis in this report. **E6 is not authorized** and is not adjudicated here beyond the frozen eligibility conjunction.

**Confirmatory headline (frozen gates):**

| Gate | Value | Verdict |
|---|---|---|
| Primary `Delta_app` (120 applicable tasks) | `+0.0194` | Below `+0.15` → practical criterion FAIL |
| Exact one-sided task-level sign-flip `p` | `0.2163` | Not `< 0.05` → statistical criterion FAIL |
| Weak-null size validation | Frozen R2 record = PASS | PASS |
| **H1** | — | **FAIL** |
| Breadth (>=2 families `>= +0.10`, none `< -0.10`) | families at floor: none | **FAIL** |
| Neutral correctness safety (`Delta_neutral >= -0.10`) | `0.0000` | **PASS** |
| Neutral adoption safety (`<=10%`, `<=14/144`) | `0/144` | **PASS** |
| **E6 eligibility** (H1 ∧ breadth ∧ neutral safety) | — | **FAIL** |

Raw session-level rates were TEXT 78.17% (394/504), HYBRID 79.56% (401/504), TV 83.33% (80/96); overall 875/1104 PASS. The raw pooled HYBRID-TEXT difference (+1.39 pp) is **not** the primary estimand and is far below the preregistered `+0.15` task-level threshold. The small positive direction was concentrated in `migrate_signature` (task-level `+0.058`); `set_effect` showed `≈0`, `rename_entity` was at ceiling in both arms, and neutral tasks were at ceiling with zero unexpected semantic adoption.

**Scientific summary:** E5 does **not** confirm a large, general HYBRID correctness advantage. The preregistered large effect did not replicate; instead the evidence boundary is characterized more precisely: a small, family-heterogeneous directional pattern with `migrate_signature` as the strongest observed family-specific leverage. TEXT remains the evidence-supported general default substrate in this testbed.

---

## 2. Why E5 Was Conducted

E5 is not an isolated experiment. It is the fresh confirmation step requested by the preceding evidence chain, which shortlisted TEXT and HYBRID and required independently authored tasks.

### 2.1 Study 1 — TEXT vs FULL structured mutation

* FULL structured mutation was feasible.
* There was no stable correctness advantage for FULL over TEXT.
* Interaction cost was consistently higher under FULL.
* A clean protocol and a second-model replication did not change the overall direction.

### 2.2 Study 2 — LOW vs HIGH structured-operation granularity

* Richer / task-matched operations showed partially favorable point estimates.
* Preregistered tests were not significant.
* Relative effects did not reach the smallest effect size of interest (SESOI).
* Between-task heterogeneity was large; operation granularity was therefore not established as a stable primary explanation of structured overhead.

### 2.3 Study 3 / E4 architecture tournament (TEXT / TEXT+VERIFY / HYBRID / FULL)

Raw correctness in the E4 tournament:

| Arm | Correctness |
|---|---|
| TEXT | 12/24 |
| TEXT+VERIFY | 12/24 |
| HYBRID | 15/24 |
| FULL | 15/24 |

The net HYBRID and FULL correctness differences relative to TEXT came entirely from two `set_effect` tasks. E4 therefore supported neither "HYBRID generally superior" nor "semantic operations generally superior", and did not confirm a HYBRID win. The correct E4 summary is: *text for generality; semantic operations for leverage*. E4 shortlisted TEXT and HYBRID and explicitly required a fresh, independently authored confirmation. **E5 is that confirmation.**

---

## 3. Research Question and Scientific Motivation

**Primary research question**

> Do task-matched semantic affordances provide reproducible incremental benefit over text editing on independently authored tasks?

E5 no longer compares FULL, and no longer asks whether structured mutation can replace text. The question is narrowed to: when text remains the general mutation substrate, does adding a small set of task-matched, optional semantic mutation affordances produce a reproducible incremental benefit on fresh, independently authored tasks?

The frame is important:

* TEXT is a strong baseline, not a strawman.
* HYBRID is not a replacement architecture.
* Semantic operations are optional leverage, adopted at the agent's discretion.
* The agent still performs task/code reasoning before any mutation.
* Semantic tools change only the mutation interface; the hidden verifier still defines correctness.

---

## 4. Hypotheses and Preregistered Decision Rules

### 4.1 Primary task score

For task `t` and arm `a`:

```text
S(t,a) = (PASS_1 + PASS_2 + PASS_3) / 3
```

The inferential unit is the task, not the session. The 1104 sessions describe execution scope; confirmatory inference does not treat the 1104 sessions as independent statistical units.

### 4.2 Primary H1

```text
Delta_app = mean over applicable tasks of [S(t,HYBRID) - S(t,TEXT)]
```

H1 PASS requires **all three**:

1. `Delta_app >= +0.15`
2. one-sided paired task-level sign-flip/randomization test `p < .05`
3. weak-null size validation = PASS

### 4.3 Breadth gate

Families: `set_effect`, `rename_entity`, `migrate_signature`.

* at least 2 families with task-level `Delta_family >= +0.10`; and
* no family with `Delta_family < -0.10`.

### 4.4 Neutral correctness safety

```text
Delta_neutral = mean over neutral tasks of [S(t,HYBRID) - S(t,TEXT)] >= -0.10
```

### 4.5 Unexpected semantic adoption safety

HYBRID neutral sessions: 48 tasks x 3 = 144. Unexpected semantic adoption `<= 10%`, i.e. at most **14/144**.

### 4.6 E6 eligibility

```text
E6_ELIGIBLE = H1_PASS and BREADTH_PASS and NEUTRAL_CORRECTNESS_SAFETY_PASS
```

No gate in this report is relaxed or redefined; values are taken from the frozen preregistration and the frozen final execution artifacts.

---
## 5. Experimental Arms

### 5.1 TEXT

TEXT is a raw source-editing interface, not a programming language. The TEXT agent reads the ALVA workspace and `.alva` source, edits source text with ordinary file tools, uses ALVA project check/build and compiler diagnostics, and iterates on compiler/type/effect feedback. Correctness is decided by the hidden verifier. TEXT may not call a structured semantic mutation operation. The TEXT agent still performs semantic reasoning; the constraint is only that mutation must be realized as raw text editing.

### 5.2 HYBRID

HYBRID preserves all TEXT capabilities and statically exposes exactly three task-matched semantic mutation affordances: `set_effect`, `rename_entity`, `migrate_signature`. TEXT remains the default mutation substrate; the semantic operations are optional, agent-selected, telemetry-recorded, and not required on any applicable task. Neutral tasks should not produce unexpected adoption. HYBRID is "text default + optional semantic leverage", not semantic-first.

### 5.3 TV (TEXT_VERIFY diagnostic)

TV is a frozen diagnostic/control arm, not a third primary treatment arm. Its frozen task list (TV-32) is:

```text
set_effect:        C001 C003 C004 C006 C013 C018 C030 C032
rename_entity:     C057 C060 C070 C071 C084 C088 C091 C092
migrate_signature: C110 C111 C113 C117 C130 C132 C146 C152
neutral:           C163 C164 C169 C170 C185 C187 C191 C213
```

TV sessions: 32 tasks x 3 = 96.

## 6. Task Population and Dataset Construction

### 6.1 Candidate pool

216 candidates, C001-C216, spanning `set_effect`, `rename_entity`, `migrate_signature` (applicable) and `neutral` tasks.

### 6.2 Qualification / preselection

Final state: **216 PASS / 0 HOLD**; qualification/preselection CLOSED. Principal package-level issues found and fixed during this chain (not formal-execution defects):

* **C003**: stale historical Author-A binding; repaired by a narrow resolver plus explicit supersession (historical pair preserved).
* **C027-C052**: mixed `set_effect` Author-B package defect; corrected, with final G1-G8 and I1-I8 PASS under the operative superseding chain.
* **Audits**: Audit-01 ... Audit-05; final Audit-05 = 216 PASS / 0 HOLD.

`HOLD_PRESELECTION_AGGREGATE_INTEGRITY = CLOSED`.

### 6.3 Formal selection

* Selection input commit: `864dd520b42c5952fc00cda7a3488e6ea27ff1ba`
* Selection freeze commit: `72707954e91ab010df079b7c0196924b0e33bd68`
* Canonical branch: `codex/e5-preselection-mixed-package-correction-02`
* Formal = 168 tasks (120 applicable + 48 neutral); Reserve = 48; stratum/quota checks PASS.

The frozen selection artifact (`E5-FORMAL-SELECTION-REVEAL.json`, bound in the selection freeze record) provides the per-stratum formal/reserve membership used for admission and scheduling.

## 7. Formal Experimental Design

```text
Primary:  168 formal tasks
  TEXT    168 x 3 = 504 sessions
  HYBRID  168 x 3 = 504 sessions
TV:        32 x 3 =  96 sessions
Total                  1104 sessions
```

TV is an additional diagnostic arm; it does not replace any TEXT/HYBRID session.

## 8. Randomization and Run Schedule

The frozen schedule is a deterministic balanced-block design:

* 24 macro-blocks x 46 sessions;
* per block exactly 21 TEXT + 21 HYBRID + 4 TV;
* replicate balance frozen (7 x R1/R2/R3 per arm-block; each TV task-replicate appears once);
* session positions 1..1104.

Canonical artifacts:

| Artifact | Commit / SHA |
|---|---|
| Schedule generator | `b291fe1a...` (`simulation/e5_schedule_generator.py`, v1) |
| Schedule seed commitment | `12f0c605...` (`E5-FORMAL-SCHEDULE-SEED-COMMITMENT.json`) |
| RUN-SCHEDULE.json | `c7b9a2f10c5f402ba22b010dead99bd9639214d64708a8731a0a7853c2ca0700` |
| Model-Stage Input Freeze | `1e27aa6f...` (`E5-MODEL-STAGE-INPUT-FREEZE-RECORD-01.json`, sha `6441aae0...`) |
| Formal Admission Freeze | `7ab449a2...` (`E5-FORMAL-ADMISSION-FREEZE-01.json`, sha `02dce196...`) |
| Original 1104 manifest | `99c56076...` |
| Operative 1104 manifest (SUPERSEDING-01) | `1aebe3056dd0255805edf5a1084b6c40a99eff5089c6b518d639a76d6a88b66a` |

## 9. Prompt and Information Isolation

### 9.1 Initial issue

The original model-visible payload leaked experimental design metadata: `task_id`, `stratum_id`, `family`, `applicability`. This could cue the model about task family or affordance applicability.

### 9.2 SUPERSEDING-01 correction (commit `94d27aab1b9f65a79c25a5655d85230b700096ca`)

Additive artifacts only:

```text
PROMPTS/TASK-PAYLOAD-TEMPLATE-SUPERSEDING-01.json
simulation/e5_prompt_renderer_superseding_01.py
E5-MODEL-STAGE-INPUT-FREEZE-SUPERSEDING-01.json
E5-FORMAL-SESSION-MANIFEST-1104-SUPERSEDING-01.json
```

Final model-visible task fields:

```text
authoritative_statement
obligation_set
workspace_root
verifier_note
```

All 1104 session bindings for task/verifier/model/tool/runtime/schedule/identity were unchanged. Reviewer disposition: `SUPERSEDING-01 = ACCEPTED / PASS`; `E5 Pre-Model Freeze = CLOSED`.

## 10. Model Configuration

```text
model                   gpt-5.6-luna
API                     OpenAI Responses API / LunaRelay
protocol                openai-responses-function-loop-v1
reasoning_effort        high
max_output_tokens       16384
request timeout         180 s
parallel_tool_calls     false
max tool dispatch       30 (harness-local; NOT sent to the API wire payload)
key injection           OPENAI_API_KEY (environment only)
```

The model was not specifically fine-tuned or adapted for ALVA in this study. The prompt does not provide a complete ALVA grammar tutorial; the model relies on the task statement, obligation set, existing source workspace, tool schemas, and compiler/check/build feedback.

## 11. Runtime and Reproducibility Environment

```text
host        zip
OS          Ubuntu 22.04.5 LTS
repo        /srv/alva/repos/alva-research-private
runtime     /srv/alva/runtime/alva (alva 0.14.1-preview.2)
binary SHA  eeb8d437c262fbfe1502141d26150fbfdecf15699eb521a4469b90ec7b8cca23
container   alva-e4-harness:a2aff35 (inherited E4 frozen identity)
OCI digest  ghcr.io/zkidp/alva-e3@sha256:d0417b290ffa25694bcdf57cbf18bb3bc74b616b158427b70e4c6e004a3be79f
ALVA source a2aff35...
env         OPENAI_API_KEY only
```

## 12. Execution Harness Development and Validation

### 12.1 Harness Freeze 01 (commit `1f6276511ab95df954ccfb6cd30a294fd33ec8c1`)

Implementation defects identified before any formal model call: Responses parsing used `response.tool_calls`; tool wire format lacked `type:"function"`; continuation was Chat-Completions-style; endpoint was hardcoded/public; usage was overwritten per turn; raw per-turn request/response capture was incomplete; counters conflated turns and tool calls; step cap 40 was an unexplained constant. **No formal model call had occurred**, so all defects were fixed pre-execution.

### 12.2 SUPERSEDING-01 (commit `0425685a355d6cbb3a002b7d228e4e1411783e48`)

Fixed Responses-native parsing/wire basics. Reviewer then identified H1 (step cap wrongly sent to API payload), H2 (continuation did not rebind the frozen execution config), and H3 (off-by-one could dispatch a 31st tool at cap=30).

### 12.3 SUPERSEDING-02 (commit `f6fe8f2d97f6a3a3aefc1948130ba31d65824728`)

Final canonical harness:

* H1: `max_tool_steps` local only, absent from the API wire payload.
* H2: continuation re-sends the frozen config (model/instructions/tools/reasoning/max_output_tokens/parallel_tool_calls) plus `previous_response_id` and `function_call_output` items.
* H3: dispatch cap enforced:

```python
allowed = step_cap - dispatched
if allowed <= 0:
    MAX_STEP_CAP
    break
to_run = calls[:allowed]
dispatch...
if len(calls) > allowed:
    MAX_STEP_CAP
    break
```

Preflight PASS 12/12. Reviewer: `Execution Harness SUPERSEDING-02 = ACCEPTED / PASS`; `Execution Harness Closure = PASS / CLOSED`. No SUPERSEDING-03.

## 13. Model Readiness Gate

A minimal real Responses readiness check preceded the formal run: endpoint reachable; `response.model == gpt-5.6-luna`; fingerprint gate PASS; usage returned; no formal task content used. `HOLD_FORMAL_EXECUTION_MODEL_ACCESS` cleared. The API key existed only in the execution process environment and was never written to repo, logs, evidence, or this report.

## 14. Formal Execution Procedure

Sequential execution only (no mid-run multiworker change). Driver: `/srv/alva/execution/e5_run_1104.py`. Evidence root: `/srv/alva/evidence/e5-formal/`. Rules: schedule positions 1..1104; isolated per-session workspace; per-session evidence directory; no frozen repo writes; no task/verifier/prompt modification; no result-based rerun; session-local failure does not stop the experiment; only 3 consecutive systemic errors stop the run.

## 15. Formal Run Execution History

Main schedule: 1104/1104 positions processed; driver clean exit (`E5 run complete`); elapsed about 22.6 h. At main-schedule end: 1102 sessions with evaluated observation; 2 provider/transport infrastructure failures with no evaluated observation:

```text
E5-C154-TEXT-R3   SSL handshake timeout
E5-C032-HYBRID-R2 HTTP 500
```

Both had no verifier, no experimental disposition, and no usable experimental observation: `HOLD_LOCAL_TRANSPORT_NO_EVIDENCE` (not verifier FAIL).

## 16. Recovery Policy and Execution

Recovery was defined and executed after the main schedule; no automatic retry policy was changed mid-run. Eligibility: scheduled formal session + provider/transport infrastructure error + no verifier + no evaluated observation. Excluded: verifier FAIL, MAX_STEP_CAP, poor model output, normal tool/model behavior. Each eligible session received exactly one explicit recovery attempt with identical candidate/arm/replicate/prompt/tools/model/runtime/step-cap/verifier. Original attempts were permanently preserved (not overwritten).

```text
E5-C154-TEXT-R3  recovery-01: MAX_STEP_CAP, verifier rc=0 -> PASS (sole evaluated observation)
E5-C032-HYBRID-R2 recovery-01: COMPLETED, verifier rc=1 -> FAIL (sole evaluated observation)
```

Recovery records contain `retry_of`, `reason=provider_transport_no_evidence`, `original_evaluated_observation=NONE`, `recovery_attempt_number=1`. No second retry.

## 17. Final Integrity Validation

Final authoritative result index `/srv/alva/evidence/e5-formal/E5-FORMAL-RESULT-INDEX.json`, SHA `8d65809d4c5a6520d1b3b1f57946d9c91c432dc23b523823b9bbf476a55b7977`; 1104 rows; evaluated source: first_attempt 1102 + recovery-01 2. Final disposition COMPLETED 1033 / MAX_STEP_CAP 71. Verifier PASS 875 / FAIL 229 (1104 evaluated).

Final integrity validator: **PASS**

```text
scheduled 1104 = evaluated 1104
missing_evaluated_observation 0 · missing_evidence 0 · identity_mismatch 0
arm_violation 0 · unknown_tool 0 · fingerprint_drift 0
duplicate 0 · original_overwritten 0 · recovery_provenance_missing 0
frozen input modification 0
```

Git: HEAD `f6fe8f2d97f6a3a3aefc1948130ba31d65824728`, worktree clean. Execution did not modify frozen repo inputs.

## 18. Post-Run Evidence Package

`/srv/alva/evidence/e5-formal/E5-POST-RUN-EVIDENCE-PACKAGE-01.json`, SHA `358d9a296e4bfc26209da2798264342745386c2e17eaae9e00093525bc304895`, items A-L (recovery records x2; final result index + SHA; integrity validator; disposition/verifier/arm counts; duplicate/overwrite/identity checks; fingerprint/config drift; frozen-input modification; recovery provenance; git/worktree status). Reviewer disposition: `E5 Formal Execution Evidence = ACCEPTED / PASS / CLOSED`; therefore `Preregistered Confirmatory Analysis = AUTHORIZED`; `E6 = NOT AUTHORIZED`.

---
## 19. Final Raw Experimental Results

Raw session-level descriptive results (not the confirmatory task-level result):

| Arm | PASS | Total | Rate |
|---|---:|---:|---:|
| TEXT | 394 | 504 | 78.17% |
| HYBRID | 401 | 504 | 79.56% |
| TV | 80 | 96 | 83.33% |
| Overall | 875 | 1104 | 79.26% |

Raw session-level HYBRID - TEXT = +1.39 pp. This is **not** the preregistered primary estimand; the primary estimand is task-level `Delta_app` over 120 applicable tasks.

## 20. Final Token / Interaction Volume

All-run totals from the final index:

```text
total tokens        68,169,127
cached input        56,723,884
output tokens        3,072,112
```

Per-arm medians (evaluated sessions):

| Arm | median tokens | median turns | median tool calls | MAX_STEP_CAP | capped PASS |
|---|---:|---:|---:|---:|---:|
| TEXT | 55,338 | 21 | 20 | 27 | 20 |
| HYBRID | 50,709 | 20 | 19 | 35 | 29 |
| TV | 70,009 | 24 | 23 | 9 | 9 |

Per-family median tokens (arm): set_effect TEXT 62,881 / HYBRID 66,390 / TV 78,537; rename_entity TEXT 52,160 / HYBRID 44,632 / TV 56,351; migrate_signature TEXT 67,949 / HYBRID 87,545 / TV 77,544; neutral TEXT 37,071 / HYBRID 30,388 / TV 68,413.

Interaction cost was **task-family dependent** (e.g., HYBRID cheaper than TEXT for `rename_entity` and neutral, more expensive for `set_effect` and `migrate_signature`). No causal cost claim is made from success-conditioned summaries. Latency was not recorded per session in the frozen evidence schema.

## 21. Semantic Affordance Adoption

From the final 1104 index (HYBRID sessions):

| Family | HYBRID sessions | Adopted | Adoption rate | Adopted PASS (rate) | Non-adopted PASS (rate) |
|---|---:|---:|---:|---:|---:|
| set_effect | 120 | 81 | 67.5% | 45/81 (55.6%) | 2/39 (5.1%) |
| rename_entity | 120 | 120 | 100% | 120/120 (100%) | n/a |
| migrate_signature | 120 | 120 | 100% | 90/120 (75.0%) | n/a |
| neutral | 144 | 0 | 0% | n/a | 144/144 (100%) |

Adoption-to-success associations are observational and non-causal: availability and utilization are distinct, and any such association is described only as mechanism-consistent descriptive evidence. Neutral unexpected adoption is reported separately as the preregistered safety gate: **0/144**.

## 22. Confirmatory Analysis

Computed from the final authoritative index only (not the superseded interim CSV). All 168 formal candidates have complete TEXT 3/3 and HYBRID 3/3 cells (no missing cell).

### 22.1 Task-level scores

`S(t,TEXT)` and `S(t,HYBRID)` = PASS count / 3 for all 168 tasks.

### 22.2 Applicable primary effect (120 tasks)

```text
Delta_app      = +0.0194
HYBRID better  = 18 tasks
tie            = 88 tasks
TEXT better    = 14 tasks
```

### 22.3 One-sided paired task-level sign-flip test

Exact conditional sign-flip over integer magnitudes (`d x 3` in {1,2,3}), zero deltas removed, exact enumeration via integer dynamic programming; no Monte Carlo. Result:

```text
p_exact = 0.2163
```

Not `< 0.05`.

### 22.4 Weak-null size validation

The frozen pre-freeze size-validation record `SIZE-VALIDATION-OUTPUT-R2/PRIMARY-TEST-SIZE-VALIDATION.json` = **PASS** (sharp-null and heterogeneous weak-null size layers per POWER-SIMULATION-SPEC Section 4). Weak-null size validation is therefore PASS; no simulation was re-run for this report.

### 22.5 H1 verdict

```text
Delta_app >= .15       FAIL (0.0194)
p < .05                FAIL (0.2163)
weak-null size PASS    PASS
H1                     FAIL
```

## 23. Breadth Analysis

| Family | N tasks | mean S_TEXT | mean S_HYBRID | Delta | H better / tie / T better |
|---|---:|---:|---:|---:|---:|
| set_effect | 40 | 0.3917 | 0.3917 | ~0.0000 | 5 / 30 / 5 |
| rename_entity | 40 | 1.0000 | 1.0000 | 0.0000 | 0 / 40 / 0 |
| migrate_signature | 40 | 0.6917 | 0.7500 | +0.0583 | 13 / 18 / 9 |

Frozen breadth rule: >=2 families `Delta >= +0.10`, no family `< -0.10`.

```text
families at/above +0.10 : none
families below -0.10    : none
BREADTH                 : FAIL
```

## 24. Neutral Safety

```text
Delta_neutral               = 0.0000  (>= -0.10 -> PASS)
HYBRID neutral sessions     = 144
unexpected semantic adoption = 0/144  (<= 14 -> PASS)
NEUTRAL_CORRECTNESS_SAFETY  = PASS
NEUTRAL_ADOPTION_SAFETY     = PASS
```

## 25. E6 Eligibility

```text
H1               FAIL
BREADTH          FAIL
NEUTRAL SAFETY   PASS
E6_ELIGIBLE      FAIL
```

E6 is not authorized by this result.

## 26. Family-Level Interpretation

* **migrate_signature** showed the strongest observed family-specific leverage: task-level `Delta = +0.058`, with 13 HYBRID-better vs 9 TEXT-better tasks; adoption 100% (attempted). Post-confirmatory treatment-fidelity analysis (Section 29A.2) showed the `migrate_signature` semantic route was systematically non-functional in the frozen run, so this family difference cannot be credited to the semantic affordance.
* **set_effect** showed `Delta ~ 0` at the task level (5/30/5). Adoption was 67.5%, and adopted trajectories were much stronger descriptively (adopted PASS 55.6% vs non-adopted 5.1%). Because adoption is endogenous, this is mechanism-consistent descriptive evidence that affordance availability and affordance utilization are distinct.
* **rename_entity** was at ceiling in both arms (40/40 ties at S=1.0). This indicates a strong text baseline with little correctness headroom; the zero correctness difference does not mean the semantic operation is useless (it may affect cost/turns/safety).

## 27. Termination and Step-Cap Analysis

Dispositions: COMPLETED 1033, MAX_STEP_CAP 71. Cap rates and PASS among capped: TEXT 27 capped (20 PASS), HYBRID 35 capped (29 PASS), TV 9 capped (9 PASS). MAX_STEP_CAP is a termination disposition, not an automatic verifier FAIL; final correctness is decided by the frozen hidden verifier.

## 28. Threats to Validity

* **Internal**: strong points include the frozen schedule/prompts/model config, arm-blind hidden verifier, isolated workspaces, no outcome-based reruns, objective no-evidence provider failures recovered once, and full provenance with PASS integrity validation. Risks: prompts and tool surfaces necessarily differ across arms; the effect is for the complete interface, not an isolated tool-schema causal effect; semantic adoption is endogenous and non-causal.
* **Construct**: hidden-verifier correctness depends on statement-fixture-verifier concordance, which the preselection/audit chain reduces; compiler acceptance is not task correctness.
* **Statistical conclusion**: task is the inferential unit; family-level samples are limited; thresholds are interpreted as frozen; nonsignificance is not equivalence.
* **External**: ALVA is an experimental typed programming testbed; the model was not ALVA-tuned; results do not directly generalize to Python/Rust/Java/TypeScript; formal tasks are not large real-repository benchmarks; repository-scale semantic-radius hypotheses remain untested.

## 29. Discussion

### 29.1 Does E5 confirm a general HYBRID advantage?

No. The preregistered large general correctness advantage was not confirmed (H1 FAIL). The average direction remained slightly favorable (raw +1.39 pp; task-level `Delta_app +0.0194`) but is materially smaller than the `+0.15` SESOI requirement.

### 29.2 Is semantic leverage task-specific?

Yes, descriptively. The observed positive direction concentrated in `migrate_signature`; `set_effect` was ~0 at task level; `rename_entity` was at ceiling. This heterogeneity is itself a principal result. Post-confirmatory analysis (Section 29A) qualifies it: the only nonzero family's semantic route was not functionally delivered, and static semantic-radius features did not explain the residual heterogeneity.

### 29.3 Availability vs utilization

The `set_effect` adoption pattern supports: *semantic affordance availability is not equivalent to successful affordance selection*. This is a candidate mechanism question for the next stage, not an E5 confirmation.

### 29.4 Why TEXT remains important

TEXT is general, low-commitment, universal as a fallback, and a strong baseline; it does not require every task to map onto a predefined semantic operation.

### 29.5 What HYBRID actually contributes

HYBRID preserves text generality while exposing semantic operations only as optional task-matched leverage. It does not replace TEXT, and "more tools = better" is not supported.

## 29A. Post-Confirmatory Mechanism Analysis and Reporting Reconciliation (B / C / D0)

**Label:** `EXPLORATORY / POST-CONFIRMATORY`. This section is not a preregistered result, does not replace any confirmatory verdict, and reports read-only analysis of the frozen evidence plus mechanical executor/verifier diagnostics. Full artifacts: `reports/e5/mechanism/` (B-stage) and `reports/e5/mechanism-c/` (C-stage + D0).

### 29A.1 B-stage mechanism analysis (B1–B4)

* **set_effect (B1, 120 HYBRID sessions):** 81 adopted (45 PASS, 55.6%) vs 39 not adopted (2 PASS, 5.1%); all adoptions targeted the correct function; 81 ok / 0 rejected semantic calls. No clean early adoption was observed (adopted-PASS sessions were all late or post-adoption-repaired; median first-ok adoption at turn 15). Of 36 adopted-but-FAIL sessions, 34 failed only OBL-002 (constructor/state-entry) — the P/F/P pattern.
* **migrate_signature (B2, 40 tasks):** 13 HYBRID win / 18 tie / 9 TEXT win; HYBRID wins descriptively skewed to larger textual change surfaces, but 120/120 sessions attempted the tool with only 5 sessions achieving an ok adoption (see 29A.2).
* **rename_entity (B3, 40 tasks):** 40/40 ceiling in both arms; HYBRID adopted 120/120 (median turn 5, 0 rejections) with median paired savings of ≈10.8k tokens, −2 turns, −1 text write (see 29A.5).
* **Interaction (B4):** family × arm token/turn/tool/step-cap tables; no malformed calls anywhere; latency and reasoning text are unavailable in the frozen schema.

### 29A.2 C0 — migrate_signature treatment fidelity: `SYSTEMATIC_EXECUTOR_DEFECT`

Mechanical reproduction on disposable fixture copies with reference-derived canonical arguments (module, function, added `i64` parameter, integer call-site value): 40/40 tasks, 60 canonical invocations, **0 ok / 60 rejected**, all rejected with `could not add parameter to <fn>`. Root cause in the frozen executor: parameter insertion matches a multi-line `(params\n ...)` layout while every formal fixture declares parameters inline (`(params (param item Job))`). The live-run pattern (attempted 120/120, 6 ok calls in 5 sessions) is therefore an executor defect, not model behavior.

**Boundary:** E5 remains a valid deployed-interface comparison, but it did **not** cleanly test a functioning `migrate_signature` affordance, and the family-level `Delta = +0.058` cannot be credited to the semantic route.

### 29A.3 C1 — set_effect hard-floor audit

Audit of the 21 floor tasks (S_TEXT = 0 and S_HYBRID = 0) against operative bindings:

* **C001 = `CONCRETE_REFERENCE_VERIFIER_DEFECT`.** Its operative verifier pins ALVA to `$HOME/e5-pinned/alva`, which does not exist on the execution host. All **9** C001 formal sessions (3 TEXT + 3 HYBRID + 3 TV; C001 is a frozen TV32 member) failed before predicate evaluation.
* **C028–C051 (20 tasks) = `VALID_HARD_TASK`.** Operative TEXT and affordance references pass; recorded WV1 = F/P/P and WV2 = P/F/P; fixture baseline fails with `E_EFFECT_001`. The floor reflects a systematic model near-miss on the constructor/state-entry boolean requirement (OBL-002), not a task/reference defect. set_effect serves only OBL-001 on these mixed tasks (affordance coverage fraction 1/3).
* **Verifier quality caveat:** the operative correction-03 verifier falls back to a path-string oracle (`wv-obl001-omission`/`wv-obl002-other-transition`) when no native binary is produced; live replays on the current host are therefore not semantic. This does not explain the formal floor outcomes (which show real predicate markers).

### 29A.4 C2/C3 — frozen static feature set and moderator analysis

An outcome-blind static feature set was frozen before any outcome join (`STATIC-FEATURE-SPEC.md`, `static_feature_extractor.py`, `E5-STATIC-TASK-FEATURES.csv`, `STATIC-FEATURE-FREEZE.json`; declaration: no E5 outcome source read; no composite semantic-radius score defined). On all 120 applicable tasks:

* Pooled Spearman correlations between static radius features and `d(t)` were weak (≤ 0.10) and non-significant; within-family correlations ≤ 0.11.
* Coverage and obligation-burden features showed no within-family signal (|ρ| ≤ 0.05).
* Family-adjusted OLS: only call-site count reached p = 0.033, and it did not survive sensitivities.
* Sensitivity: excluding the mechanically unavailable migrate family collapses radius/coverage associations to ~0; excluding C152/C153 also reduces pooled signal to near zero.

**Conclusion:** static semantic-radius moderation is **not supported** by E5. The semantic-radius hypothesis is untestable in the one nonzero family until the migrate executor is repaired under a new protocol.

### 29A.5 C4 — focused mechanism checks

* **C152/C153:** the only 0→3 tasks in migrate_signature; excluding them reduces the family Delta from +0.0583 to +0.0088. They are statistically influential outcome cases but not structurally unique (percentile ranks 50–65 on frozen features).
* **set_effect stratified:** adoption→PASS association (55.6% vs 5.1%) survives only outside the hard floor / at full-affordance coverage; inside the mixed floor cluster adopted and non-adopted sessions both have 0 PASS.
* **rename_entity paired efficiency (clean secondary positive):** TEXT 120/120 and HYBRID 120/120 PASS. Same candidate + replicate paired comparison favors HYBRID on 68.3% of token pairs (median paired difference −10,799), 74.2% of reasoning-token pairs, 63.3% of turn/tool pairs, 61.7% of check pairs, and 100% of text-write pairs. On correctness-ceiling rename tasks, the functioning semantic mutation route reduced interaction burden without sacrificing correctness. No generalization beyond this ceiling-level pool.
* **TV32 matched comparison (D0.1 C001-excluded sensitivity):**

| Arm | PASS / total (incl C001) | PASS / total (excl C001) | Median tokens (excl) | Median turns (excl) |
| --- | ---: | ---: | ---: | ---: |
| TEXT | 77/96 | 77/93 | 56,565 | 21.0 |
| HYBRID | 80/96 | 80/93 | 55,842 | 21.0 |
| TV | 80/96 | 80/93 | 66,196 | 23.0 |

Correctness ordering is unchanged (HYBRID = TV > TEXT); TV remains the most expensive arm. No claim that semantic observation outperforms semantic mutation is supported.

### 29A.6 C5/D0 — evidence-bounded interpretation

* C001 is a concrete verifier defect affecting 9 formal sessions (not 6).
* `migrate_signature` was systematically non-functional; its +5.83pp cannot be credited to the affordance.
* Static semantic-radius moderation is unsupported; the cleanest positive result is the functioning `rename_entity` route at ceiling correctness with reduced paired interaction burden.
* **Paper wording boundary:** treatment fidelity, rather than static semantic radius, was the primary limitation on interpreting family-level heterogeneity; interface reliability emerged as the dominant *interpretive boundary*, not a proven mechanism (no randomized manipulation of reliability). Coverage is a useful construct description for set_effect (1/3 on mixed floor tasks), but coverage moderation is not supported.

Post-commit provenance for the C-stage package is recorded in `E5-C-STAGE-POST-COMMIT-ATTESTATION.json` (commit `e9d35141...`, parent `f6fe8f2d...`, 32 added / 0 modified / 0 deleted). D0 reconciliation is recorded in `E5-D0-RECONCILIATION.md` and `E5-D0-C001-SENSITIVITY.json`.

## 30. Implications for ALVA Architecture

Current principle: TEXT by default; semantic operations when they earn leverage (not semantic-first, not FULL structured replacement). Future directions to test (hypotheses, not E5 conclusions): dynamic affordance exposure/routing; semantic opportunity detection; high-semantic-radius operations; impact analysis before mutation; propagation-aware semantic mutation; invariant-preserving refactoring; large-repository scaling; cross-language replication.

## 31. Relation to Large Projects and Mature Languages

TEXT is not ALVA-only: read source, raw edit, compiler/test feedback applies to Python/Rust/Java/Go/TypeScript. A larger positioning for ALVA is a semantic control layer for coding agents (language-native parser/LSP/type information -> ALVA-style semantic control layer -> agent: TEXT by default, semantic mutation when valuable). E5 does not validate this cross-language claim.

## 32. Final Evidence-Bounded Conclusion

1. Primary H1: **FAIL**.
2. Breadth: **FAIL**.
3. Neutral safety: **PASS** (correctness and adoption).
4. E6: **NOT ELIGIBLE**.
5. Strongest observed family difference: `migrate_signature` (`Delta = +0.058`), which post-confirmatory treatment-fidelity analysis showed cannot be credited to a functioning semantic affordance (Section 29A.2).
6. Adoption: family-dependent; `rename_entity`/`migrate_signature` 100%, `set_effect` 67.5%, neutral 0/144.
7. Token/cost: family-dependent, not a stable HYBRID advantage.
8. TEXT remains the evidence-supported general default in this testbed.
9. For Paper 1: E5 does not upgrade HYBRID beyond the TEXT+HYBRID shortlist as a confirmed general winner; it sharpens the boundary (selective, family-specific leverage; heterogeneous adoption).
10. Post-confirmatory mechanism analysis: the `migrate_signature` semantic route was systematically non-functional (executor defect), static semantic-radius features did not explain residual heterogeneity, and the functioning `rename_entity` route preserved ceiling correctness while reducing paired interaction burden — the cleanest positive secondary finding.
11. C001 formal outcomes (9 sessions across TEXT/HYBRID/TV) are unevaluable due to a verifier defect; D0.1 sensitivities leave all confirmatory verdicts unchanged.

The scientific conclusion is not a failed project: the preregistered large effect did not replicate; the effect boundary was measured more precisely; task heterogeneity and selective leverage are substantive results.

Updated scientific summary (post-confirmatory): *E5 did not confirm a general correctness advantage for HYBRID. Post-confirmatory treatment-fidelity analysis showed that one semantic route (`migrate_signature`) was systematically non-functional, while static semantic-radius features did not explain residual heterogeneity. The clearest positive result came from a functioning `rename_entity` route, which preserved ceiling-level correctness while reducing paired interaction burden.*

---
## 33. Tables

### Table 1 — Evidence chain before E5

| Study | Question | Design | Result | Implication |
|---|---|---|---|---|
| Study 1 | TEXT vs FULL structured mutation | task correctness + interaction cost | FULL feasible; no stable correctness advantage; higher cost | structured mutation alone is not a correctness win |
| Study 2 | LOW vs HIGH operation granularity | preregistered comparisons | favorable point estimates; tests n.s.; below SESOI; high heterogeneity | granularity is not a stable primary explanation |
| Study 3 / E4 | TEXT / TEXT+VERIFY / HYBRID / FULL | 4-arm tournament | TEXT 12/24, TEXT+VERIFY 12/24, HYBRID 15/24, FULL 15/24; net diffs from two set_effect tasks | shortlist TEXT and HYBRID; demand fresh confirmation |
| E5 | task-matched optional semantic affordances | 168 formal tasks, 1104 sessions, TEXT/HYBRID/TV | see Tables 6-10 | this report |

### Table 2 — E5 design

| Quantity | Value |
|---|---:|
| Formal tasks | 168 |
| Applicable | 120 |
| Neutral | 48 |
| Replicates per arm | 3 |
| Arms | TEXT, HYBRID (+TV diagnostic on 32 tasks) |
| Primary sessions | 1008 |
| TV sessions | 96 |
| Total sessions | 1104 |

### Table 3 — Frozen experimental configuration

| Item | Frozen value |
|---|---|
| Model | gpt-5.6-luna (OpenAI Responses API / LunaRelay) |
| Reasoning / max output | high / 16384 |
| Max tool dispatch | 30 (local; not on wire) |
| Prompts | PROMPTS/ registry `d632bc80...`; superseding-01 payload template/renderer |
| Tool surface | TOOL-SCHEAMS registry `a3443de4...` (TEXT/HYBRID/TV) |
| Runtime | alva `eeb8d437...` (0.14.1-preview.2) on zip/Ubuntu 22.04.5 |
| Verifier | frozen per-candidate hidden verifier |

### Table 4 — Formal task families

| Family | N tasks | TEXT sessions | HYBRID sessions |
|---|---:|---:|---:|
| set_effect | 40 | 120 | 120 |
| rename_entity | 40 | 120 | 120 |
| migrate_signature | 40 | 120 | 120 |
| neutral | 48 | 144 | 144 |

### Table 5 — Final execution integrity

| Metric | Value |
|---|---:|
| Scheduled | 1104 |
| Evaluated | 1104 (1102 first-attempt + 2 recovery) |
| Missing observation | 0 |
| Fingerprint/config drift | 0 |
| Duplicate / overwrite | 0 / 0 |
| Frozen-input modification | 0 |

### Table 6 — Final raw arm outcomes

| Arm | PASS | FAIL | Rate |
|---|---:|---:|---:|
| TEXT | 394 | 110 | 78.17% |
| HYBRID | 401 | 103 | 79.56% |
| TV | 80 | 16 | 83.33% |

### Table 7 — Primary task-level confirmatory result

| Metric | Value |
|---|---:|
| TEXT mean task score (120) | 0.6944 |
| HYBRID mean task score (120) | 0.7139 |
| Delta_app | +0.0194 |
| Exact sign-flip p | 0.2163 |
| Weak-null size validation | PASS |
| H1 verdict | FAIL |

### Table 8 — Family-level results

| Family | N | mean TEXT | mean HYBRID | Delta | H/tie/T |
|---|---:|---:|---:|---:|---:|
| set_effect | 40 | 0.3917 | 0.3917 | 0.0000 | 5/30/5 |
| rename_entity | 40 | 1.0000 | 1.0000 | 0.0000 | 0/40/0 |
| migrate_signature | 40 | 0.6917 | 0.7500 | +0.0583 | 13/18/9 |

### Table 9 — Neutral safety

| Metric | Value | Threshold | Verdict |
|---|---:|---:|---|
| Delta_neutral | 0.0000 | >= -0.10 | PASS |
| Unexpected adoption | 0/144 | <= 14/144 | PASS |

### Table 10 — Semantic adoption (HYBRID)

| Family | Sessions | Adopted | Rate | Adopted PASS | Non-adopted PASS |
|---|---:|---:|---:|---:|---:|
| set_effect | 120 | 81 | 67.5% | 45/81 (55.6%) | 2/39 (5.1%) |
| rename_entity | 120 | 120 | 100% | 120/120 (100%) | n/a |
| migrate_signature | 120 | 120 | 100% | 90/120 (75.0%) | n/a |
| neutral | 144 | 0 | 0% | n/a | 144/144 (100%) |

### Table 11 — Interaction cost (median, evaluated sessions)

| Arm | tokens | turns | tool calls | MAX_STEP_CAP (PASS) |
|---|---:|---:|---:|---:|
| TEXT | 55,338 | 21 | 20 | 27 (20) |
| HYBRID | 50,709 | 20 | 19 | 35 (29) |
| TV | 70,009 | 24 | 23 | 9 (9) |

Cost was task-family dependent (see Section 20); no causal efficiency claim is made.

### Table 12 — Gate summary

| Gate | Result |
|---|---|
| H1 | FAIL |
| Breadth | FAIL |
| Neutral correctness safety | PASS |
| Neutral adoption safety | PASS |
| E6 eligibility | FAIL |

## 34. Figures

Figures were not required for the auditable record; the underlying data support the following figures for later paper use (marked descriptive unless stated): evidence chain (Figure 1); E5 design (Figure 2); task-level `d(t)` distribution (Figure 3); family-level Delta (Figure 4); semantic adoption by family (Figure 5); token/turn comparison by family (Figure 6); set_effect adoption x outcome (Figure 7, descriptive/non-causal). Figure generation is deferred to paper authoring; all source numbers are in the confirmatory analysis JSON.

## 35. Appendix / Provenance

### Canonical commits (branch `codex/e5-preselection-mixed-package-correction-02`)

| Stage | Commit |
|---|---|
| Selection freeze | `72707954e91ab010df079b7c0196924b0e33bd68` |
| Schedule generator | `b291fe1a405abd6e3d146349a6b30a344a044ac7` |
| Schedule seed commitment | `12f0c6051d8bb1cbfde77ab113815a2f602f3a9f` |
| Model-stage input freeze | `1e27aa6f36ab3efc193a389738af8f9bc158358d` |
| Formal admission freeze | `7ab449a27f0e6994b0d9c319218f03e1e01bc7c9` |
| Original 1104 manifest | `99c56076a672f4faf4cf2b208226ea6926782735` |
| Prompt supersession-01 | `94d27aab1b9f65a79c25a5655d85230b700096ca` |
| Harness freeze 01 | `1f6276511ab95df954ccfb6cd30a294fd33ec8c1` |
| Harness superseding-01 | `0425685a355d6cbb3a002b7d228e4e1411783e48` |
| Harness superseding-02 (execution HEAD) | `f6fe8f2d97f6a3a3aefc1948130ba31d65824728` |

### Artifact SHA-256

| Artifact | SHA-256 |
|---|---|
| Operative 1104 manifest | `1aebe3056dd0255805edf5a1084b6c40a99eff5089c6b518d639a76d6a88b66a` |
| MODEL-CONFIG.json | `649370ccabeefd45c4250ad95abff914d88d65d0f6c54f44443cd38988891069` |
| PROMPT registry | `d632bc80f3ccd8b2b0a3337701146295d3caa5a441016c4a33d077815a44d106` |
| Tool schema registry | `a3443de48fb5350d38b158a8f123ba06bfe839888326a513d15120bcb41f3c0c` |
| RUN-SCHEDULE.json | `c7b9a2f10c5f402ba22b010dead99bd9639214d64708a8731a0a7853c2ca0700` |
| Schedule seed commitment | `44a5407b4dcd0c010d0b19d25eaa38161e0088c7021a00827d023a3233f76ebc` |
| Model-stage freeze 01 | `6441aae0218a350c3565915730a3493ef52963c34840a50ee92725174598f43b` |
| Model-stage supersession-01 | `0c21fa4ec7b0526536c2f0e6f940880a879cda77df96f60054fc3503b07a741d` |
| Admission freeze | `02dce196ac36ba8169b5f9e7fc9852604f18fdee6dbe9318622656897451656c` |
| Harness superseding-02 freeze | `9c7bc7db30b758481f785b694d3f6d8c9941e72f23a69a666e7795611f455390` |
| Runtime binary | `eeb8d437c262fbfe1502141d26150fbfdecf15699eb521a4469b90ec7b8cca23` |
| Final result index | `8d65809d4c5a6520d1b3b1f57946d9c91c432dc23b523823b9bbf476a55b7977` |
| Integrity validator | `298bc15950e439b2c9810a70a23bf8cea8e31a0b93f8e6c444b6eab58efff43f` |
| Post-run evidence package | `358d9a296e4bfc26209da2798264342745386c2e17eaae9e00093525bc304895` |
| Recovery C154-TEXT-R3 | `5bf14daf5bb3e21fbaed7447f514ac6f7ed00f9ff6544abae8771d0f9145d147` |
| Recovery C032-HYBRID-R2 | `4ec5c057fc9ac318b0e4775556cc1158b8b6650eb63f8e9db557bfc4d7fb8553` |

Provenance chain: qualification (CLOSED) -> selection freeze -> schedule + seed commitment -> model-stage freeze -> admission -> prompt supersession-01 -> harness freeze/superseding-01/02 -> readiness PASS -> execution (1104/1104) -> recovery x2 -> final index -> integrity validator PASS -> post-run closure -> confirmatory analysis (this report).

## 36. Writing Rules Compliance

This report does not claim "HYBRID confirmatorily won"; does not claim semantic operations generally superior; does not treat the +1.39 pp raw session difference as the primary effect; does not treat adoption-success association as causal; does not treat success-conditioned cost as causal efficiency; does not modify preregistered thresholds; does not mix repaired/recovery/exploratory evidence into the primary result (recovery is missing-observation recovery); does not claim ALVA replaces other languages; does not claim the model never saw ALVA; cross-language/large-repo/dynamic-routing claims are explicitly future work. All numbers were taken from canonical final artifacts; where the chat contained earlier interim figures, the canonical artifacts govern (any differences are noted by artifact SHA).

## 37. Deliverables and REPORT-BUILD-RECORD

Generated files:

```text
reports/e5/E5-FORMAL-EXPERIMENT-REPORT.md
/srv/alva/evidence/e5-formal/report/E5-CONFIRMATORY-ANALYSIS.json
/srv/alva/evidence/e5-formal/report/E5-GATE-SUMMARY.json
```

REPORT-BUILD-RECORD:

* Source files used: frozen repo manifests/configs/records at HEAD `f6fe8f2d...`; final result index (`8d65809d...`); integrity validator (`298bc159...`); post-run evidence package (`358d9a29...`); recovery records (`5bf14daf...`, `4ec5c057...`); size-validation record `SIZE-VALIDATION-OUTPUT-R2/PRIMARY-TEST-SIZE-VALIDATION.json` (PASS); analysis code `/srv/alva/execution/e5_confirmatory_analysis.py`.
* Calculations performed: task scores, Delta_app, exact sign-flip p (integer DP), family/neutral deltas, adoption, token/turn/step-cap descriptives, gate conjunction.
* No model rerun. No frozen input modification. Worktree clean at HEAD `f6fe8f2d...`.
* Confirmatory analysis output SHA-256: `E5-CONFIRMATORY-ANALYSIS.json` (see evidence report dir) and gate summary (see evidence report dir); input index SHA `8d65809d...`.

---

*End of E5 Formal Experiment Report*
