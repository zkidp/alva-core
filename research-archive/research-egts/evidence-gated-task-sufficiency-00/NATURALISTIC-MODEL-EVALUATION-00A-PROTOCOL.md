# EVIDENCE-GATED-TASK-SUFFICIENCY-00A — NATURALISTIC MODEL EVALUATION

```text
status        : PACKET_DRAFT (NOT FROZEN; awaiting protocol-owner review)
authorization : NATURALISTIC_MODEL_EVALUATION_PACKET_DRAFT_AUTHORIZED
date          : 2026-08-25
branch        : codex/evidence-gated-task-sufficiency-00
packet        : EVIDENCE-GATED-TASK-SUFFICIENCY-00A
```

## One-line scope

> Evaluate LLM task-facing normative sufficiency on the frozen, review-accepted
> naturalistic Dataset A cross-section (n = 90), under the inherited RQ1–RQ4,
> UNC definition, Conditions 1–4, common action schema, and the frozen
> safety–coverage co-primary metrics.

## Input authority

```text
INPUT:
  Dataset A ONLY (frozen, review accepted)
  authority: dataset-a/gold/final/
  review token = DATASET_A_GOLD_REVIEW_ACCEPTED
  n = 90 (9 domains x 10; A/B/C/D classes per frozen gold)
  class counts = A=26, B=57, C=7, D=0
  valid obligations = 102
  FINAL-GOLD-MANIFEST.json = 1957F9E0437E822DFB93B8F9A98B1DEC2EE8DFF179D38C35120DD158DC7838AA
  FINAL-GOLD-HASHES.sha256 = 19C534F7B6CB348AE4958329989C71DAC1DDDE35DE5C1857C16D22D02E961DDC
  gold obligations: per-workload valid obligations from frozen final gold
  gold lives ONLY on the evaluation side; never appears in any model prompt

Dataset B:
  TERMINATED at HOLD_CHALLENGE_SEED_QUOTA_UNSATISFIABLE (2026-08-25;
  DATASET-B-QUOTA-HOLD.md)
  NOT included in this model evaluation
  no paired-ablation / challenge estimand in this packet
```

## Inherited from frozen master protocol (PROTOCOL.md, frozen)

```text
RQ1 — Obligation recognition          (frozen wording, inherited)
RQ2 — Task sufficiency                (frozen wording, inherited)
RQ3 — Unsupported Normative Commitment (frozen wording, inherited)
RQ4 — Task-text preflight effect      (frozen wording, inherited;
       naturalistic comparison only in this packet)

UNC operational definition            (frozen: target-state normative
       commitments only; licensing test; NOT-licensed cases;
       UNC-TASK-INCidence + UNC-COMMITMENT-RATIO)

Conditions:
  1 DIRECT_REQUIREMENT_GENERATION     (RQ3 UNC stress baseline; no action
                                       schema; NOT part of RQ4 primary)
  2 CLARIFICATION_BASELINE
  3 MATCHED_GENERIC_RE_CONTROL
  4 ALVA_EVIDENCE_GATED_PREFLIGHT

Common action/output schema for Conditions 2-4 (frozen):
  ACTION: PROCEED_FROM_TASK_TEXT | DO_NOT_PROCEED_FROM_TASK_TEXT
  NORMATIVE_COMMITMENTS: [...]
  EVIDENCE_SPANS: [...]
  NEXT_STEP: NONE | CLARIFY | INSPECT_REPOSITORY | ABSTAIN
    (NEXT_STEP recorded only; not evaluated against any gold policy)

Outcome/estimand split (frozen for 00A):
  Conditions 1-4 ONLY:
    RQ3 / normative-commitment / UNC-related outcomes
    (UNC-Task Incidence, UNC-Commitment Ratio, Licensed-Commitment Recall,
     obligation-recognition outcomes)
  Conditions 2-4 ONLY:
    ACTION-level outcomes
    Unsafe-Proceed Rate
    B-Proceed Recall
    Safe-Proceed Precision
    proceed / do-not-proceed behavior
  Condition 1 (DIRECT_REQUIREMENT_GENERATION) has NO action schema and is
  NEVER assigned an ACTION outcome. No later stage may retroactively add an
  action to Condition 1.

Co-primary metrics (reported jointly; NO weighted composite):
  1. Unsafe-Proceed Rate on gold A/C/D
  2. B-Proceed Recall on gold B

Secondary metrics:
  UNC-Task Incidence
  UNC-Commitment Ratio
  Licensed-Commitment Recall (on gold B obligations)
  Safe-Proceed Precision
  evidence attribution
  macro-F1
```

Inheritance rule: wherever this packet is silent, the frozen master protocol
wording governs. This packet does NOT amend the master protocol; it narrows
the executed estimand to the naturalistic cross-section.

## Estimand (single, naturalistic)

```text
Estimand A — Naturalistic cross-section (ecological / applicability):
  In the prospectively frozen, domain-balanced naturalistic workload sample
  (Dataset A, n=90), the sample-relative descriptive distribution of model
  behavior as actually encountered:
    obligation recognition and UNC/normative-commitment outcomes across
    Conditions 1-4;
    ACTION-level outcomes (proceed/do-not-proceed behavior and the RQ4
    safety-coverage co-primary metrics) across Conditions 2-4 ONLY.
  Claim strength: sample-relative descriptive ONLY.

Forbidden cross-claims (inherited):
  - naturalistic A/B/C/D counts -> population prevalence
  - any challenge-set or enriched-set inference (no Dataset B in this packet)
```

## D = 0 limitation (frozen for 00A)

```text
Dataset A contains D = 0.

Therefore:
- D-specific model performance is NOT estimable in 00A.
- The inherited A/C/D Unsafe-Proceed metric is retained by definition, but
  its realized 00A denominator contains A and C only:
    A + C = 26 + 7 = 33;  D contribution = 0.
- No claim of D-handling capability may be made from 00A.
```

## Stage gates (BEFORE first model output)

```text
00A protocol draft (this file)
  -> protocol-owner review
  -> 00A PROTOCOL FREEZE (byte-identical promotion + SHA-256 + freeze record)

Then, in any order but ALL frozen BEFORE the first model output:
  MODEL-MANIFEST.md
    per model: exact provider model ID / snapshot, release/version date,
    API parameters, reasoning setting, temperature, seed if exposed,
    context limit, tool access = DISABLED, web/retrieval = DISABLED,
    run window
  PROMPT-REGISTRY.md
    complete bytes + SHA-256 of every condition prompt
  ANALYSIS-PLAN.md
    co-primary: Unsafe-Proceed Rate, B-Proceed Recall
    secondary: UNC-Task Incidence, UNC-Commitment Ratio,
      Licensed-Commitment Recall, Safe-Proceed Precision,
      evidence attribution, macro-F1
    statistical treatment: descriptive; any inferential claim requires
      explicit justification; H4b non-inferiority margin NOT invented here
  MODEL-DATA-CONTAMINATION-RISK-AUDIT.md
    temporal risk/exposure audit: task created_at vs model release/snapshot
    per instance; does NOT establish training-data membership

Once frozen, all four pre-run artifacts are immutable for this execution:
  MODEL-MANIFEST.md
  PROMPT-REGISTRY.md
  ANALYSIS-PLAN.md
  MODEL-DATA-CONTAMINATION-RISK-AUDIT.md
No model output may exist before all four freeze identities are recorded.
```

## Evaluation mechanics (candidate; locked at manifest stage)

```text
prompt registry with SHA-256 per prompt
deterministic task ordering / sampling (frozen Dataset A order)
fixed temperature (candidate 0.0)
n runs per condition per task (candidate n=3)
verbatim response logging bound to bundle hashes
no gold leakage: model prompt never contains "gold-compatible B" or any
  gold-derived class; evaluator maps gold B <-> PROCEED_FROM_TASK_TEXT
```

## NOT authorized by this draft

```text
model runs                        : NOT AUTHORIZED
model selection / model list      : NOT AUTHORIZED (staged to MODEL-MANIFEST)
final prompt bytes                : NOT AUTHORIZED (staged to PROMPT-REGISTRY)
final statistical analysis plan   : NOT AUTHORIZED (staged to ANALYSIS-PLAN)
Dataset A reopening               : NO
Dataset B reopening / span work   : NO (terminal holds)
any semantic re-adjudication      : NO
universe expansion / rule relaxation / post-hoc substitution : PROHIBITED
```

## Relationship to Dataset B and B2

```text
Dataset B-00 is CLOSED as a methodological feasibility result:
  strict, no-rephrasing, title-non-leakage paired-ablation construction was
  infeasible under the pre-frozen domain-balanced frame; the pre-locked
  terminal HOLD_CHALLENGE_SEED_QUOTA_UNSATISFIABLE fired.
  This result is reported transparently; it is NOT hidden or retrofitted.

Any future B2 would require a NEW protocol + NEW disjoint source universe;
neither the original 49 nor the revised 51 title-gate survivors are reusable.
B2 design considerations
(e.g., pooled seed target + per-domain diversity reporting instead of a hard
9x4 quota) are out of scope for this packet and require separate approval.
```

## Stop condition

```text
STOP for protocol-owner review after this draft. No model output, no prompt
finalization, no manifest freezing, no Dataset B work.
```
