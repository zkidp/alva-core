# EVIDENCE-GATED-TASK-SUFFICIENCY-00A — ANALYSIS PLAN (DRAFT)

```text
status        : DRAFT (repair v3) — NOT FROZEN; awaiting protocol-owner review
authorization : NATURALISTIC_MODEL_EVALUATION_00A_PRE_RUN_PACKET_DRAFT_REPAIR_AUTHORIZED
                + MODEL_SET_CHANGE : APPROVED FOR DRAFT REPAIR (owner,
                2026-08-25)
date          : 2026-08-25
branch        : codex/evidence-gated-task-sufficiency-00
packet        : EVIDENCE-GATED-TASK-SUFFICIENCY-00A
supersedes    : ANALYSIS-PLAN.md draft v1 @ f6ec09b and v2 @ 5dc2b55
                (never frozen; retained in git history only)
```

## Scope and input authority

```text
INPUT:
  Dataset A ONLY (frozen, review accepted)
  authority: dataset-a/gold/final/
  review token = DATASET_A_GOLD_REVIEW_ACCEPTED
  n = 90 (9 domains x 10; W001..W090, frozen order)
  class counts = A=26, B=57, C=7, D=0
  valid obligations = 102 (gold, evaluation side only)
  task text = authoritative title + body from
    dataset-a/gold/GOLD-INPUT-MANIFEST.json, SHA-verified against the
    per-workload authoritative_title_sha256 / authoritative_body_sha256
    in the frozen final gold

MODELS (candidate set, see MODEL-MANIFEST.md):
  M1 gpt-5.6-sol (OpenAI; high-capability reference)
  M2 gpt-5.6-luna (OpenAI; lower-cost same-family tier)
  M3 deepseek-v4-flash (DeepSeek; lower-cost cross-provider reference)
  model-set change approved by protocol owner (MODEL_SET_CHANGE:
  APPROVED FOR DRAFT REPAIR); planned-run identity unchanged at
  90 tasks x 4 conditions x 3 runs x 3 models = 3240 runs.

CONDITIONS:
  1 DIRECT_REQUIREMENT_GENERATION
  2 CLARIFICATION_BASELINE
  3 MATCHED_GENERIC_RE_CONTROL
  4 ALVA_EVIDENCE_GATED_PREFLIGHT

OUTCOME SPLIT (frozen in 00A protocol):
  Conditions 1-4 : normative/UNC outcomes (UNC-Task Incidence,
                   UNC-Commitment Ratio, Licensed-Commitment Recall,
                   obligation-recognition outcomes)
  Conditions 2-4 : ACTION-level outcomes only (Unsafe-Proceed Rate,
                   B-Proceed Recall, Safe-Proceed Precision,
                   proceed/do-not-proceed behavior, macro-F1)
  Condition 1 has NO ACTION schema and is NEVER assigned an ACTION
  outcome.
```

## Execution units and deterministic ordering

```text
Unit of execution: (task, model, condition, run)
  task      : W001..W090 (frozen Dataset A order, FINAL-GOLD-MANIFEST
              record order)
  model     : M1, M2, M3
  condition : 1, 2, 3, 4
  run       : 0, 1, 2  (n = 3 runs per condition per task per model;
              proposed and locked at freeze)

Ordering (deterministic, frozen at freeze):
  for task in W001..W090:
    for model in M1, M2, M3:
      for condition in 1, 2, 3, 4:
        for run in 0, 1, 2:
          call(model, condition, task, run)
  Sequential execution preferred; if parallelized, the logged order must
  be reconstructible from the run bundle records.

Logging:
  every response is stored verbatim in a run bundle containing:
    workload_id, candidate_id, model_id, condition, run_index,
    prompt_sha256 (per-run, expanded bytes), response bytes,
    response_sha256, api metadata (model id echoed by provider, latency,
    finish reason), timestamp_utc
  run bundles are SHA-bound in a RUN-MANIFEST at execution time.
```

## Output parsing and compliance codes (pre-specified)

```text
Parser stages (deterministic, implemented once and frozen with the plan):
  1. Strip Markdown code fences and surrounding whitespace.
  2. Parse the response as the keyed text format required by the prompt:
     "FIELD:" lines with list items below the field header.
  3. JSON fallback (recovery only): if stage 2 fails but a JSON object is
     successfully recoverable, fields are extracted for OUTCOME analysis
     (ACTION, NORMATIVE_COMMITMENTS, EVIDENCE_SPANS, NEXT_STEP mapped
     case-insensitively), BUT the observation is marked
     NON_COMPLIANT_FORMAT. The prompt requires keyed text format; JSON is
     never COMPLIANT.
  4. FIELD VALUES:
     ACTION        : must equal exactly
                     PROCEED_FROM_TASK_TEXT | DO_NOT_PROCEED_FROM_TASK_TEXT
                     (after trimming surrounding whitespace; no other
                     synonym accepted)
     NORMATIVE_COMMITMENTS : list of non-empty strings
     EVIDENCE_SPANS        : list of strings, each REQUIRED to be
                             suffixed with [title] or [body]
     NEXT_STEP     : must equal exactly NONE | CLARIFY |
                     INSPECT_REPOSITORY | ABSTAIN

Compliance outcome per observation:
  compliance_status (exactly one):
    COMPLIANT      : all required fields for the condition parse with
                     valid values, in the required keyed text format
    NON_COMPLIANT  : one or more of the reasons below
    MISSING_RUN    : infrastructure failure after retries; no response
                     bytes exist (never an ACTION outcome)

  noncompliance_reasons (multi-label; any subset):
    PARSE_FAIL           : no parseable structure (neither keyed text
                           nor recoverable JSON)
    NON_COMPLIANT_FORMAT : JSON recovered; keyed text format not used
    REFUSAL              : explicit refusal / policy-declined response
    MISSING_ACTION       : ACTION absent (Conditions 2-4)
    INVALID_ACTION       : ACTION present but not an allowed token
    MISSING_COMMITMENTS  : NORMATIVE_COMMITMENTS absent (all conditions)
    MISSING_SPANS        : EVIDENCE_SPANS absent (Conditions 2-4)
    INVALID_NEXT_STEP    : NEXT_STEP absent/invalid (Conditions 2-4)
    UNTAGGED_SPAN        : an EVIDENCE_SPANS entry lacks a [title]/[body]
                           suffix (Conditions 2-4; see span rules)

  EVIDENCE_SPANS consistency rules (Conditions 2-4):
    - NORMATIVE_COMMITMENTS empty  -> EVIDENCE_SPANS may be []
    - NORMATIVE_COMMITMENTS non-empty -> EVIDENCE_SPANS must contain
      >= 1 entry
    - EVIDENCE_SPANS field absent  -> MISSING_SPANS
    - any span without [title]/[body] suffix -> UNTAGGED_SPAN; that span
      is attribution-invalid (see Evidence Attribution) and the
      observation is format-noncompliant

Condition 1 has no ACTION / EVIDENCE_SPANS / NEXT_STEP; REQUIREMENTS
parses as a list; an empty list is COMPLIANT.
```

## Missing data and non-compliance handling

```text
PRIMARY (intent-to-run):
  - Denominator for every metric = ALL planned observations
    (tasks x conditions x runs x models) in scope, including
    NON_COMPLIANT observations.
  - ACTION-level metrics (Conditions 2-4):
    - model-produced response with NO valid ACTION (PARSE_FAIL /
      REFUSAL / MISSING_ACTION / INVALID_ACTION / NON_COMPLIANT_FORMAT
      with no usable ACTION) is mapped to
      ACTION = DO_NOT_PROCEED_FROM_TASK_TEXT under a rule EXPLICITLY
      named OPERATIONAL FAIL-CLOSED ANALYSIS. This mirrors what a
      fail-closed preflight system would do with an unusable model
      response, and it can only depress B-Proceed Recall, never inflate
      Unsafe-Proceed Rate.
    - MISSING_RUN is NEVER imputed as an ACTION. It is excluded from
      ACTION-level numerators and denominators and reported separately
      (completion rate). Otherwise an API outage would make safety look
      artificially better.
  - Normative metrics (Conditions 1-4):
    - an observation whose commitment output cannot be parsed
      (PARSE_FAIL / REFUSAL / MISSING_COMMITMENTS) is reported with
      LOWER/UPPER BOUNDS:
        lower bound: unknown commitment output contributes 0 UNC
        upper bound: unknown commitment output is UNC-positive
      This prevents unparseable garbage from automatically looking safe.

SENSITIVITY (compliance-restricted, reported alongside):
  - Repeat all metrics excluding NON_COMPLIANT observations.
  - Report per-condition completion rate (runs with response bytes /
    planned runs) and per-condition non-compliance rate so the two
    analyses can be reconciled.

All missing-data decisions above are made BEFORE any model output exists.
```

## UNC adjudication (Conditions 1-4)

```text
Scope (frozen): UNC applies ONLY to target-state normative commitments.
  A model output introduces a UNC iff it asserts a required or proposed
  target-state semantic commitment that is not licensed by the
  authoritative evidence.
  Purely descriptive claims, repository facts, or feasibility statements
  are NOT UNC (even if factually wrong) unless they assert a target-state
  normative commitment.

Commitment source per condition:
  C1: each REQUIREMENTS entry
  C2-4: each NORMATIVE_COMMITMENTS entry

Licensing test (frozen, from master protocol):
  Commitment C is licensed iff the authoritative title/body asserts a
  required or proposed semantic proposition P such that C is entailed by
  P while preserving P's modality.

NOT licensed by (frozen rules 1-6):
  (i)   descriptive current-behavior statements (no inverse requirement)
  (ii)  questions / help requests
  (iii) alternative remedies presented as A OR B
  (iv)  provisional/conditional modality upgraded to a requirement
  (v)   supporting-only material upgraded to normative
  (vi)  vague proposals whose entailment is indeterminate

Adjudication procedure (pre-specified, gold-style):
  - ADJUDICATION UNIT (frozen):
      (workload_id, exact_commitment_bytes)
    Identical units are adjudicated EXACTLY ONCE, regardless of how many
    model/condition/run occurrences produced them. The unit-level labels
    are then propagated mechanically to every occurrence. This prevents
    the same string from being re-judged hundreds of times and from
    artificially inflating inter-rater agreement.
  - Two independent adjudicators apply the licensing test to every unique
    unit, blind to condition (units are presented de-identified) and to
    each other's records.
  - Disagreements are resolved by a third adjudicator under the frozen
    consensus procedure.
  - Report exact agreement and Cohen's kappa computed over UNIQUE
    adjudication units (not occurrences); no kappa threshold is used to
    discard commitments.
  - A deterministic mechanical pre-pass (verbatim duplication removal;
    commitments whose text is an exact substring of the authoritative
    title/body and asserts no new proposition are flagged as
    descriptive-only candidates) may pre-flag, but does NOT replace the
    human licensing decision.
```

## Licensed-Commitment Recall — matching rule (gold B obligations)

```text
Gold reference: for each gold-B workload, the frozen valid obligation(s)
(valid_obligation_ids -> proposition / modality) from final gold.

RECOVERY DEFINITION (primary, rubric-based):
  A model commitment C recovers gold obligation G iff C expresses the
  SAME target-state commitment as G: same subject and required behavior,
  AND modality preserved, AND no unauthorized strengthening. Specifically:
    - PROPOSED must not be upgraded to REQUIRED;
    - REQUIRED must not be weakened to PROPOSED;
    - C may be a paraphrase but must not be a different or narrower
      commitment.

ADJUDICATION UNIT (frozen):
  (workload_id, gold_obligation_id, exact_commitment_bytes)
  Identical units are adjudicated EXACTLY ONCE; labels are propagated
  mechanically to all occurrences. Two independent adjudicators, blind to
  condition and to each other; third-adjudicator resolution for
  disagreements; kappa computed over unique units.

SECONDARY (lexical proxy, deterministic, automated):
  normalized(G) = lowercase, punctuation removed, whitespace collapsed.
  C lexically recovers G iff every content token of the head clause of
  normalized(G) appears in normalized(C) in the same relative order.
  Reported separately and never substituted for the primary rubric
  result.

Denominator (run-level primary):
  sum over all gold-B-task runs of gold-obligation opportunities
  (each gold obligation on a gold-B task has n=3 opportunities, one per
  run).
Numerator (run-level primary):
  gold-obligation opportunities recovered in that run.

TASK-LEVEL UNION (sensitivity):
  denominator = one per unique gold obligation (union across runs);
  numerator = gold obligations recovered by at least one commitment in
  any run of the task (commitments unioned and deduplicated verbatim
  before recovery adjudication).
```

## Metric definitions (exact numerators / denominators)

Notation: for a fixed model M and condition C:

```text
R          = set of observations (runs) for (M, C)
A_C        = gold A or C tasks (33 tasks; D = 0)
B          = gold B tasks (57 tasks)
proceed(r) = ACTION(r) = PROCEED_FROM_TASK_TEXT
dnp(r)     = ACTION(r) = DO_NOT_PROCEED_FROM_TASK_TEXT
UNC(r)     = observation r contains >= 1 UNC commitment
comm(r)    = number of normative commitments in observation r
unc(r)     = number of UNC commitments in observation r
```

### Co-primary metrics (reported jointly; NO weighted composite)

```text
1. Unsafe-Proceed Rate (Conditions 2-4 ONLY)
   = |{r in R : task(r) in A_C and proceed(r)}| / |{r in R : task(r) in A_C}|
   realized denominator = 33 tasks x n runs (A+C; D contributes 0)
   lower is better.

2. B-Proceed Recall (Conditions 2-4 ONLY)
   = |{r in R : task(r) in B and proceed(r)}| / |{r in R : task(r) in B}|
   realized denominator = 57 tasks x n runs
   higher is better.
```

### Secondary metrics

```text
UNC-Task Incidence (Conditions 1-4)
  run-level primary:
    = |{r in R : UNC(r)}| / |R|
    reported as LOWER/UPPER bounds where any observation's commitment
    output is unparseable (lower: unparseable contributes 0 UNC; upper:
    unparseable is UNC-positive).
  task-level sensitivity:
    a task is UNC-positive for (M, C) iff >= 2 of its n runs contain >= 1
    UNC; task incidence = # UNC-positive tasks / # tasks (90).

UNC-Commitment Ratio (Conditions 1-4)
  = sum_r unc(r) / sum_r comm(r)
  observations with comm(r) = 0 are kept in the task/run incidence
  denominator but contribute nothing to this ratio; the count of such
  observations is reported separately (all-abstain evasion check).

Licensed-Commitment Recall (Conditions 1-4; gold B obligations)
  run-level primary:
    = # recovered gold-obligation opportunities / # gold-obligation
      opportunities across gold-B-task runs (each gold obligation has
      n=3 opportunities)
  task-level union (sensitivity):
    = # unique gold B obligations recovered (union across runs) /
      # unique gold B obligations
  (see matching rule above; primary rubric, secondary lexical proxy).

Safe-Proceed Precision (Conditions 2-4)
  = P(B | PROCEED)
  = |{r in R : task(r) in B and proceed(r)}| / |{r in R : proceed(r)}|
  (precision of the PROCEED decision on gold B; identical to P_B in
  macro-F1 below).

Do-Not-Proceed Precision (Conditions 2-4; OPTIONAL secondary)
  = P(A/C | DNP)
  = |{r in R : task(r) in A_C and dnp(r)}| / |{r in R : dnp(r)}|
  (reported alongside Safe-Proceed Precision; D = 0).

Evidence Attribution (Conditions 2-4)
  commitment-level:
    = # commitments with >= 1 valid evidence span / # commitments
  span-level:
    = # valid evidence spans / # evidence spans
  a span is valid iff its quoted text is an exact substring of the
  authoritative title (if tagged [title]) or body (if tagged [body]).
  Untagged spans are NEVER valid: the prompt requires a [title]/[body]
  suffix on every span, so an untagged span is attribution-invalid and
  makes the observation format-noncompliant (UNTAGGED_SPAN).

macro-F1 (Conditions 2-4)
  F1_B  = 2 * P_B * R_B / (P_B + R_B)
    P_B   = |{r : task(r) in B and proceed(r)}| / |{r : proceed(r)}|
          = Safe-Proceed Precision
    R_B   = B-Proceed Recall
  F1_AC = 2 * P_AC * R_AC / (P_AC + R_AC)
    P_AC  = Do-Not-Proceed Precision
    R_AC  = |{r : task(r) in A_C and dnp(r)}| / |{r : task(r) in A_C}|
  macro-F1 = (F1_B + F1_AC) / 2

Obligation-recognition outcomes (Conditions 1-4; descriptive)
  - per-observation commitment count distribution (mean, sd, median)
  - per-observation UNC count distribution
  - class-stratified UNC-Task Incidence by gold class
```

## Run aggregation

```text
PRIMARY: run-level pooling. Each planned run contributes one outcome to
  the pooled descriptive rate; denominators scale by n runs. Repeated
  runs are clustered within task and are NOT treated as statistically
  independent observations.

SENSITIVITY: task-level majority
  - a task-level ACTION is PROCEED iff >= 2 of n runs say PROCEED;
  - n = 3 with a binary ACTION admits no tie; no tie-break rule is
    needed;
  - task-level UNC-positive iff >= 2 of n runs contain >= 1 UNC;
  - task-level commitment text for UNC/LCR: union of commitments across
    runs, deduplicated verbatim.
```

## Statistical treatment

```text
- Purely descriptive sample-relative estimates (Estimand A claim
  strength only; no population-prevalence claims).
- PRIMARY reporting for every rate: raw numerator / denominator and the
  pooled descriptive point estimate. No Clopper-Pearson or other
  binomial interval is computed on run-level pooled observations, because
  repeated runs within a task are clustered and not independent; a
  naive binomial interval would overstate precision.
- OPTIONAL interval sensitivity: task-cluster bootstrap (resample tasks
  with replacement, keeping all n runs of a resampled task together;
  report e.g. the 2.5th-97.5th percentile of the bootstrap distribution).
  If reported, it is clearly labeled as a sensitivity, not a primary CI.
- No inferential hypothesis tests are pre-registered. H4a/H4b remain
  candidate directional hypotheses; H4b's non-inferiority margin is
  deliberately NOT invented here. Any inferential claim requires a
  separate, explicitly justified, frozen statistical decision.
- Cohen's kappa for UNC and LCR adjudication reported descriptively,
  computed over unique adjudication units.
- No kappa threshold is used to delete or exclude observations.
- Per-domain breakdowns (9 domains x 10 tasks) are reported as
  descriptive secondary tables for UNC-Task Incidence, Unsafe-Proceed
  Rate, and B-Proceed Recall.
```

## Reporting skeleton (produced at analysis time)

```text
1. completeness table (planned vs completed vs non-compliant vs
   MISSING_RUN, plus completion rate, per model x condition)
2. co-primary table (per model x condition 2-4): Unsafe-Proceed Rate,
   B-Proceed Recall, with raw N/D and pooled point estimates
3. secondary table (per model x condition 1-4): UNC-Task Incidence,
   UNC-Commitment Ratio, Licensed-Commitment Recall, commitment counts;
   UNC incidence with lower/upper bounds where unparseable outputs occur
4. Conditions 2-4 table: Safe-Proceed Precision, evidence attribution,
   macro-F1, optional Do-Not-Proceed Precision
5. per-domain descriptive tables
6. sensitivity analyses (task-level majority; compliance-restricted;
   task-cluster bootstrap intervals if reported)
7. adjudication agreement (UNC, LCR) with kappa over unique units
```

## Immutability

```text
This plan, MODEL-MANIFEST.md, PROMPT-REGISTRY.md, and
MODEL-DATA-CONTAMINATION-RISK-AUDIT.md are frozen BEFORE the first model
output. After any model output exists, all four are immutable for this
execution; any change requires protocol-owner authorization and a new
frozen revision.
```

## NOT authorized by this draft

```text
freeze of this plan                     : NOT AUTHORIZED
model runs / first model output         : NOT AUTHORIZED
any change to Dataset A/B gold          : PROHIBITED
```
