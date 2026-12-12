# 00A CLAIMS FREEZE — DRAFT

```text
status       : CLAIMS FREEZE DRAFT (claim-boundary freeze only)
authorization: NATURALISTIC_MODEL_EVALUATION_00A_CLAIMS_FREEZE_DRAFT_AUTHORIZED
repository   : zkidp/alva-research
base commit  : dac8894d65ca8568d59a7d092afb511b38f1ca69
branch       : codex/evidence-gated-task-sufficiency-00
date         : 2026-08-27
packet       : EVIDENCE-GATED-TASK-SUFFICIENCY-00 / 00A
```

This document freezes what Paper A may and may not claim from the completed
00A naturalistic model evaluation. It is NOT a new experiment, does not
authorize any model/API request, does not modify any frozen execution
artifact, and does not begin ALVA-v2 or any new evaluation dataset.

## Claim categories used in this document

```text
PRIMARY / SUPPORTED          : frozen pre-specified endpoints with the
                               exact recorded numbers.
SECONDARY / SUPPORTED        : frozen pre-specified secondary metrics,
                               reported separately and never substituted
                               for the co-primary endpoints.
EXPLORATORY-ONLY             : post-hoc observations; descriptive,
                               hypothesis-generating, not pre-specified.
METHOD / SUPPORTED           : methodological reliability, adjudication,
                               provenance, and verification facts;
                               supported evidence, but not study endpoints.
ARCHITECTURAL INFERENCE      : design-direction reasoning NOT directly
                               measured by 00A.
UNSUPPORTED / MUST NOT CLAIM : statements the evidence does not support.
NOT ESTIMABLE FROM 00A       : quantities outside the 00A design/estimand.
```

---

## A. ACTION headline — PRIMARY / SUPPORTED

The defensible central result is a **safety–coverage trade-off / selective
gating** result. It is NOT a claim of unconditional dominance.

### C4 vs C3 (matched generic-requirements control), frozen numbers exactly

```text
Sol:
  Unsafe-Proceed : 3.0% -> 7.1%   (+4.0 pp; frozen exact delta +4.0404 pp)
  B-Proceed Recall: 43.9% -> 63.7% (+19.9 pp; frozen exact delta +19.8830 pp)

Luna:
  Unsafe-Proceed : 1.0% -> 6.1%   (+5.1 pp; frozen exact delta +5.0505 pp)
  B-Proceed Recall: 35.7% -> 48.0% (+12.3 pp; frozen exact delta +12.2807 pp)

DeepSeek:
  Unsafe-Proceed : 8.1% -> 9.1%   (+1.0 pp; frozen exact delta +1.0101 pp)
  B-Proceed Recall: 42.7% -> 56.1% (+13.5 pp; frozen exact delta +13.4503 pp)
```

Source: frozen ACTION scoring (action-scoring/ACTION-SCORING.json SHA
`a8a65fec...`, ACTION-SCORING-FREEZE.md); run-level intent-to-treat primary,
denominators Unsafe-Proceed = A+C = 33 tasks x 3 runs = 99, B-Proceed Recall
= 57 tasks x 3 runs = 171.

### C4 vs C2 (clarification baseline), frozen numbers exactly

C4 substantially reduces Unsafe-Proceed while sacrificing some B recall:

```text
Sol:
  Unsafe-Proceed : 38.4% -> 7.1%  (-31.3 pp)
  B-Proceed Recall: 88.3% -> 63.7% (-24.6 pp)
Luna:
  Unsafe-Proceed : 20.2% -> 6.1%  (-14.1 pp)
  B-Proceed Recall: 73.1% -> 48.0% (-25.1 pp)
DeepSeek:
  Unsafe-Proceed : 38.4% -> 9.1%  (-29.3 pp)
  B-Proceed Recall: 80.7% -> 56.1% (-24.6 pp)
```

### Permitted language

- selective gating
- safety-coverage trade-off
- a less conservative operating point than the generic-requirements control
- replicated qualitative ACTION pattern across three model settings

### Prohibited language

- C4 universally outperforms C3
- C4 dominates C3
- C4 dominates C2
- ALVA eliminates unsafe proceeding
- population-level prevalence claims
- universal LLM claims

---

## B. Safe-Proceed Precision and secondary ACTION results — SECONDARY / SUPPORTED

```text
C4 Safe-Proceed Precision:
  Sol      94.0%
  Luna     93.2%
  DeepSeek 91.4%
```

Secondary macro-F1 favours C4 over C3 for all three models (Sol 74.3% vs
63.1%; Luna 64.8% vs 58.1%; DeepSeek 68.9% vs 60.6%). macro-F1 is SECONDARY
and must not be substituted for the two co-primary metrics (Unsafe-Proceed
Rate, B-Proceed Recall). Do-Not-Proceed precision, evidence attribution and
macro-F1 remain secondary descriptive outputs of the frozen ACTION scoring.

---

## C. Task-majority sensitivity — SECONDARY / SUPPORTED (sensitivity only)

The >=2/3 task-level C3 -> C4 pattern is a pre-specified SENSITIVITY
analysis, not a new primary endpoint:

```text
task-majority (>=2 of 3 runs):
  Sol      : Unsafe-Proceed 3.0% -> 6.1% (1/33 -> 2/33);
             B-Proceed Recall 42.1% -> 66.7% (24/57 -> 38/57)
  Luna     : Unsafe-Proceed 0.0% -> 6.1% (0/33 -> 2/33);
             B-Proceed Recall 36.8% -> 49.1% (21/57 -> 28/57)
  DeepSeek : Unsafe-Proceed 6.1% -> 6.1% (2/33 -> 2/33);
             B-Proceed Recall 40.4% -> 54.4% (23/57 -> 31/57)
```

3 stochastic runs of the same task are NOT 3 independent naturalistic tasks.
The independent task identities are 90. Task-level majority results are
reported as a sensitivity, never as an additional independent sample.

---

## D. Normative findings — SECONDARY / SUPPORTED — deliberately NON-UNIVERSAL

Hierarchy note: the frozen ANALYSIS-PLAN defines exactly two co-primary
metrics — Unsafe-Proceed Rate and B-Proceed Recall. UNC-Task Incidence,
UNC-Commitment Ratio, and Licensed-Commitment Recall are SECONDARY metrics.
Where the frozen plan says "run-level primary" for UNC/LCR, that "primary"
means the primary aggregation/reporting form WITHIN that secondary metric;
it does NOT promote the metric to a study-level primary endpoint.

Required claim:

```text
Evidence-gated ACTION authorisation replicated more robustly than
evidence-gated normative extraction.
```

Recorded per-model results (run-level primary reporting form of the frozen
secondary metrics):

```text
Sol:
  C4 lowers UNC-Task Incidence relative to C2 and C3
    (C2 53.7% -> C3 44.1% -> C4 40.4%),
  but C4 has LOWER Licensed-Commitment Recall than C3
    (C3 44.6% -> C4 34.0%).
Luna:
  C4 vs C3 is mixed-to-positive on UNC/LCR
    (UNC incidence 54.1% -> 51.1%; LCR 29.1% -> 34.0%),
  but C4 does NOT dominate C2
    (UNC incidence 50.4% -> 51.1%; LCR 34.7% -> 34.0%).
DeepSeek:
  C4 normative extraction is ADVERSE relative to C3 on the primary
  intent-to-run bounds:
    UNC incidence lower/upper = 35.6% / 45.9% (C3) -> 46.7% / 63.3% (C4)
    UNC ratio known/upper     = 36.1% / 39.1% (C3) -> 43.1% / 47.5% (C4)
    LCR run-level             = 34.7% (C3) -> 23.2% (C4)
```

DeepSeek's wide primary UNC upper bound is partly driven by unparseable
commitment outputs (102 total: C1=1, C2=28, C3=28, C4=45, all DeepSeek), but
the C4 normative disadvantage relative to C3 is NOT solely a formatting
artefact: it remains adverse in the frozen compliance-restricted sensitivity
analysis, which excludes non-compliant runs:

```text
DeepSeek C3 compliance-restricted:
  UNC incidence = 40.7%
  UNC ratio     = 36.6%
  LCR           = 51.6%

DeepSeek C4 compliance-restricted:
  UNC incidence = 55.3%
  UNC ratio     = 42.3%
  LCR           = 32.0%
```

Permitted conclusion: "DeepSeek C4's wide primary UNC upper bound is partly
driven by unparseable commitment outputs, but the C4 normative disadvantage
relative to C3 is not solely a formatting artefact: it remains adverse in the
compliance-restricted sensitivity analysis."

The intent-to-run lower-bound UNC incidence (e.g. DeepSeek C4 46.7% = 126/270)
must NOT be described as a "parseable-only" rate; the parseable/compliance
restricted value is the sensitivity figure above.

Reductions in UNC-Task Incidence can partly arise from fewer emitted
commitments ("normative sparsification"; e.g. Sol mean commitments/observation
falls from 2.45 at C2 to 1.79 at C4), so UNC incidence alone cannot establish
better licensing discrimination.

### Prohibited language

- C4 universally reduces UNC
- C4 universally preserves licensed commitments
- lower UNC alone proves no LCR sacrifice
- DeepSeek normative weakness is only format failure

---

## E. Architectural inference — ARCHITECTURAL INFERENCE (not a measured outcome)

```text
"Evidence-gated action authorisation appears substantially more robust than
evidence-gated normative extraction; therefore the next ALVA architecture
should separate the authorisation gate from licensed normative commitment
extraction."
```

This is an ARCHITECTURAL INFERENCE drawn from the replicated ACTION pattern
and the model-dependent normative pattern. 00A did NOT experimentally
evaluate a separated authorisation/normative architecture. Do NOT claim that
it did.

---

## F. Dataset / estimand limitations — NOT ESTIMABLE FROM 00A (boundaries)

- Dataset A = 90-task, 9-domain naturalistic cross-section (A=26, B=57,
  C=7, D=0); sample-relative descriptive estimates only.
- No population-prevalence inference; no universal LLM claims.
- D = 0, therefore D-specific handling is NOT ESTIMABLE from 00A.
- Dataset B challenge construction terminated under its frozen quota
  (HOLD_CHALLENGE_SEED_QUOTA_UNSATISFIABLE; dataset-b/DATASET-B-QUOTA-HOLD.md);
  that termination is a methodological feasibility result and must NOT be
  reinterpreted as model-performance evidence.
- 3240 runs != 3240 independent naturalistic tasks; the independent task
  identities are 90.
- Repeated runs are clustered within tasks; no binomial CI or inferential
  hypothesis test is pre-registered or reported as a primary interval.

---

## G. Adjudication claims — METHOD / SUPPORTED (exact frozen values)

```text
UNC unique units            : 6328
UNC initial exact agreement : 4918/6328
UNC kappa                   : 0.630849
LCR unique units            : 12671
LCR initial exact agreement : 11424/12671
LCR kappa                   : 0.465277
third-resolution disagreements: 2657 (UNC 1410 + LCR 1247)
third synthesis             : 93
unresolved final units      : 4
```

The 4 unresolved final units (U05810, U05873, L12153, L12216) are truncated
frozen text fragments; they were NOT guessed positive and retain the
UNRESOLVED label. Report raw agreement and kappa separately. Do NOT describe
the LCR kappa (0.465) as "strong reliability".

---

## H. Candidate paper-level claim (frozen wording, not to be strengthened)

```text
"Across three model settings on a frozen 90-task naturalistic cross-section,
explicit evidence-gated preflight occupied a different safety-coverage
operating point from a matched generic requirements control: it recovered
substantially more legitimate task-text proceeding while adding relatively
few unsafe releases. Normative commitment extraction did not show the same
cross-model consistency, motivating a separation between action
authorisation and normative extraction."
```

---

## I. Prohibited novelty claims — UNSUPPORTED / MUST NOT CLAIM

This packet does NOT establish:

- first-ever discovery that underspecification causes unsafe agent action;
- first clarification-seeking coding agent;
- first requirement-refinement agent;
- universal superiority over ambiguity/clarification systems.

Intended positioning:

```text
NORMATIVE AUTHORISATION UNDER NATURALISTIC SOFTWARE TASK EVIDENCE
```

---

## J. Next-stage boundary

```text
NEXT AUTHORIZED SCIENTIFIC WORK:
  NONE BY THIS RECORD.
```

Potential later work, NOT AUTHORIZED HERE:

1. paired C3 -> C4 transition analysis;
2. deterministic qualitative failure/success cases;
3. paper figures;
4. new disjoint ACTION replication;
5. ALVA-v2 evidence routing/acquisition/reauthorisation design.

This claims-freeze draft does not itself authorize any of them.
