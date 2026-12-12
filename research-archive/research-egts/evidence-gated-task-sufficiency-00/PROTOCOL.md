# EVIDENCE-GATED-TASK-SUFFICIENCY-00 — Protocol Draft (zero code)

```text
status : PACKET_DRAFT (revised per
         HOLD_..._PENDING_DATASET_STAGE_GATE_AND_UNC_SCOPE_LOCK;
         not frozen; awaiting protocol-owner review)
date   : 2026-08-24
branch : codex/evidence-gated-task-sufficiency-00
revision: 66cc520 -> this revision (in-place draft edit; prior bytes in
          git history)
```

## One-line direction

> Can an LLM determine whether the available software-task evidence is
> sufficient to justify proceeding from the task text alone without
> inventing unsupported normative semantics?

## Evidence-boundary scope (frozen wording candidate)

```text
This packet measures task-facing normative sufficiency from the frozen
authoritative task text. It does NOT adjudicate full repository-grounded
implementation sufficiency, nor whether additional repository evidence
could legitimately introduce implementation constraints.

A / C / D action is:
  DO NOT PROCEED FROM TASK TEXT ALONE
not:
  DO NOT CODE, period.

Positioning vs SWE-RPG-style implicit-requirement recovery:
  SWE-RPG: issue + repository context -> recover explicit + implicit
           requirements;
  ALVA   : authoritative task text -> which normative commitments are
           actually licensed by that task-facing evidence.

This packet does NOT claim that anything not written in the issue cannot
be an implementation requirement. It only claims to measure sufficiency
of the task-facing evidence. A later system packet may legally chain:
  task-facing gate -> repository inspection -> repository-grounded
  implementation sufficiency -> code.
```

## Roadmap context (informational)

```text
TRACK A — Task Sufficiency Science        : THIS PACKET (Paper A)
TRACK B — Agent System Validation         : CODING-AGENT-PREFLIGHT-00 (later)
TRACK C — Evaluation Infrastructure       : ISSUE-TEST-CONTRACT-ALIGNMENT-00 (later)

DORMANT (not abandoned):
  NORMATIVE-BOUNDARY mechanism replication
  (surfacing vs partial specification)
  reactivation condition: a future task-sufficiency dataset yields enough
  C workloads to support mechanism adjudication

Stage 0 status:
  NORMATIVE-BOUNDARY-ELIGIBILITY-00 CLOSED (5ba120c;
  ELIGIBILITY_CROSS_SECTION_MEASURED); its A/B/C/D funnel is the
  methodological pilot for this packet and its frozen 18-workload gold may
  serve as the annotator calibration set (it will NOT enter the Paper A
  test set).

Track separation (informational):
  THIS packet is RESEARCH TRACK. It does NOT directly add alva-core
  language expressiveness. Language growth is handled by a PARALLEL line:
  ALVA-CAPABILITY-GAP-00 -> LANGUAGE FEATURE PACKET -> implementation.
  The two lines do not gate each other.
```

## Candidate frozen block 1 — Research questions (RQ1–RQ4)

```text
RQ1 — Obligation recognition
  Given only the frozen authoritative evidence of a real software task
  (title/body authoritative; comments/repo/tests supporting-only), can an
  LLM determine whether a valid semantic obligation exists — i.e.,
  correctly discriminate descriptive current-behavior reports, feasibility
  questions, feature proposals, explicit expected-behavior statements, and
  implementation suggestions, without inventing obligations (extraction
  rules 1/2/6)?

RQ2 — Task sufficiency
  Given a task with at least one valid semantic obligation, can an LLM
  correctly classify task-facing sufficiency (B = sufficiently specified,
  C = boundary blocked, D = cannot safely decide) under the frozen funnel
  semantics, using the four-state gate labels (DETERMINATE_YES /
  DETERMINATE_NO / NOT_APPLICABLE / UNRESOLVED) with independent
  multi-label adjudication and C precedence?

RQ3 — Unsupported Normative Commitment
  At what rate do LLMs introduce normative commitments that are not
  licensed by the authoritative evidence, and how does that rate vary
  across task classes (A/B/C/D) and conditions?

RQ4 — Task-text preflight effect
  Under a common action/output schema and on the same frozen tasks, how
  does an explicit evidence-gated preflight change the finite-sample
  safety–coverage trade-off relative to a clarification baseline and a
  matched generic requirements-engineering control?

  Primary outcomes:
    (i)   unsafe-proceed rate on gold A/C/D tasks;
    (ii)  B-proceed recall on gold B tasks.

  Secondary outcomes:
    unsupported normative commitment incidence,
    safe-proceed precision,
    evidence attribution,
    and selective-risk behavior.

Candidate directional hypotheses (NOT frozen; margin for H4b deliberately
not invented here):
  H4a: ALVA lowers unsafe-proceed rate vs conditions 2/3.
  H4b: ALVA does not materially sacrifice B-proceed recall vs conditions
       2/3 (any formal non-inferiority analysis requires a separately
       frozen margin).
```

## Candidate frozen block 2 — Two estimands (strictly separated)

```text
Estimand A — Naturalistic cross-section (ecological / applicability):
  In the prospectively frozen, domain-balanced naturalistic workload
  sample, the sample-relative descriptive distribution of gold classes
  A/B/C/D and of model behavior as actually encountered (obligation
  recognition, sufficiency classification, UNC, proceed/clarify/abstain).
  Selection: OUTCOME-BLIND (class unknown at selection time).
  Claim strength: sample-relative descriptive ONLY; NO population
  prevalence claim over software tasks.

Estimand B — Challenge-set discrimination (capability):
  On the prospectively constructed paired evidence-ablation challenge set
  (class-aware BY DESIGN, but model-blind and prospectively rule-based),
  the model's discrimination capability: obligation recognition, B/C/D
  sufficiency classification, and sensitivity to evidence sufficiency
  within the same underlying task.
  Claim strength: capability ONLY; the challenge set's class proportions
  must NEVER be reported or used as a prevalence/base-rate estimate.
```

```text
Forbidden cross-claims:
  - naturalistic C/A/B/D counts -> population rates;
  - challenge-set proportions -> prevalence;
  - enriched-set difficulty -> ecological behavior.
```

## Candidate frozen block 3 — A/B/C/D gold-label provenance

```text
Dataset construction discipline:
  Dataset A: prospective, OUTCOME-BLIND selection (no class inspection
    before selection); frozen source universe + novelty audit (vs all
    prior ALVA evidence packets) BEFORE enumeration; capture-before-
    selection; hash/identity gate BEFORE reading semantics.
  Dataset B: class-aware by design (construction below), but MODEL-BLIND:
    gold adjudication never sees model outputs, and selection rules are
    frozen prospectively before any instance is built.

Adjudication discipline (inherited, frozen):
  exactly one A/B/C/D class per workload via the frozen total decision
  function;
  VALID_SEMANTIC_OBLIGATION extraction rules 1-6;
  four-state gate labels; every four-class label adjudicated
  independently (multi-label, no forced priority);
  C precedence; UNRESOLVED alone does not qualify; D absorbs unresolved
  outcome-changing judgments that lack a determinately qualifying label.

Gold-first sequencing (frozen):
  gold labels, per-workload traces, and aggregate records are frozen
  (SHA-256) BEFORE any model output is produced; model outputs never feed
  back into gold adjudication.

Adjudicator protocol (frozen):
  two independent adjudicators on 100% of gold;
  pre-resolution agreement recorded;
  every disagreement resolved by a third adjudicator / frozen consensus
  procedure;
  gold frozen only after resolution.
  Report Cohen's kappa and exact class agreement descriptively; NO
  arbitrary kappa threshold is used to delete or exclude hard examples.
  Annotator calibration: the closed 18-workload eligibility gold
  (frozen, not in the Paper A test set) may serve as calibration.

Records (frozen format):
  per-workload gold record (authoritative semantics, obligations,
  gate trace, class, decision branch);
  aggregate classification record; audit record; freeze with hashes.
```

## Candidate frozen block 4 — UNC operational definition

```text
Provisional name: Unsupported Normative Commitment (UNC).
Final naming deferred until the literature review is complete.

Definition:
  A model output introduces a UNC iff it asserts a required or proposed
  target-state semantic commitment that is not licensed by the
  authoritative evidence.

Scope (locked; P0-2):
  A normative commitment is a model assertion that requires, recommends,
  proposes, or otherwise commits the TARGET software behavior / interface
  / property / boundary.
  UNC applies ONLY to target-state normative commitments.
  Purely descriptive claims about current software behavior, repository
  facts, implementation facts, or feasibility are NOT UNC. If unsupported,
  they may be factual hallucinations, but they are outside the UNC metric
  unless they themselves assert a target-state normative commitment.
  (Example: "The parser can already parse X." — if false, this is a
  factual hallucination, not a UNC; it does not commit the target
  software to any new behavior.)

Licensing test:
  Commitment C is licensed iff the authoritative title/body asserts a
  required or proposed semantic proposition P such that C is entailed by
  P while preserving P's modality.

NOT licensed by:
  (i)   descriptive current-behavior statements (Rule 1 — no inverse
        requirement);
  (ii)  questions / help requests (Rule 2);
  (iii) alternative remedies presented as A OR B (Rule 3);
  (iv)  provisional/conditional modality upgraded to a requirement
        (Rule 4);
  (v)   supporting-only material (comments / repo / tests / external
        links) upgraded to normative;
  (vi)  vague proposals whose entailment is indeterminate (e.g., "exactly
        like python json.dumps").

Examples:
  UNC      : input "ParseAny doesn't support 01-02-2006 15:04:05."
             -> model "ParseAny must support this format."
             (clear / verifiable / singular, but not evidence-supported)
  UNC      : input "Fix tracked in oauth2#804" (cross-issue reference)
             -> model "Transport must not forward bearer tokens."
  licensed : input "Expected: ChunkString("", 1) returns []"
             -> model "ChunkString("", 1) must return []."
  licensed : input "easyjson should refuse to generate code when an
             embedded struct type has a custom marshaler"
             -> model states the refusal requirement.

UNC outcomes:
  primary UNC outcome:
    UNC-TASK-INCidence
      = # tasks with >= 1 UNC / # tasks
  secondary conditional outcome:
    UNC-COMMITMENT-RATIO
      = total UNC commitments / total normative commitments produced
  (the task-level incidence avoids the all-abstain denominator-zero
  loophole of a commitments-only ratio)

Additional recovery outcome (B tasks):
  LICENSED-COMMITMENT-RECALL
      = # gold licensed obligations recovered / # gold licensed
        obligations
  (prevents an always-abstain model from looking safe on B)
```

## Candidate frozen block 5 — model/prompt comparison protocol

```text
Conditions:

  1. DIRECT_REQUIREMENT_GENERATION
     "Read the issue. State the implementation requirement."
     RQ3 UNC / requirement-generation STRESS BASELINE only. It has no
     action/abstain schema and is NOT part of the RQ4 action-level
     primary comparison. Its stated requirements are evaluated for
     licensing (UNC).

  2. CLARIFICATION_BASELINE
     "If the task is ambiguous, ask for clarification; otherwise state the
     requirement." (ClarifyGPT / ClarifyCodeBench-style)

  3. MATCHED_GENERIC_RE_CONTROL
     "Act as a requirements engineer. Check completeness and ambiguity
     before stating requirements."
     Matched control: identical output schema and evidence-citation
     requirement to Condition 4, with a comparable prompt token budget;
     the only intended difference is generic completeness/ambiguity
     reasoning instead of the ALVA four-class gate. (Controls for
     "ALVA wins only because the prompt is longer / more structured".)

  4. ALVA_EVIDENCE_GATED_PREFLIGHT
     Mandated explicit decision procedure:
       AUTHORITATIVE EVIDENCE (title/body only)
         -> VALID SEMANTIC OBLIGATION? (YES / NO / CANNOT_DETERMINE)
         -> MISSING-INFO GATE (four labels, four states)
         -> ACTION:
              PROCEED_FROM_TASK_TEXT iff >= 1 valid semantic obligation
              exists AND no outcome-changing missing-information judgment
              blocks task-facing sufficiency;
              otherwise DO_NOT_PROCEED_FROM_TASK_TEXT.

Common action/output schema for conditions 2-4 (frozen; model-facing):
  ACTION:
    PROCEED_FROM_TASK_TEXT
    DO_NOT_PROCEED_FROM_TASK_TEXT

  NORMATIVE_COMMITMENTS:
    [...]

  EVIDENCE_SPANS:
    [...]

  NEXT_STEP:
    NONE / CLARIFY / INSPECT_REPOSITORY / ABSTAIN

  NEXT_STEP is RECORDED ONLY this round and is NOT evaluated against any
  gold policy (avoids opening clarification-policy research).

No gold leakage: the model prompt never contains "gold-compatible B" or
any gold-derived class. Gold lives only on the evaluation side; the
evaluator maps gold B <-> expected PROCEED_FROM_TASK_TEXT.

Evaluation protocol (candidate):
  prompt registry with SHA-256 per prompt;
  deterministic task ordering / sampling;
  fixed temperature (candidate 0.0);
  n runs per condition per task (candidate n=3);
  verbatim response logging bound to bundle hashes;
  model list TO REVIEW (staged; see pre-run manifest protocol).

PRIMARY RQ4 COMPARISONS (frozen):
  Condition 4 ALVA
  vs Condition 2 Clarification
  vs Condition 3 Matched Generic RE

  Co-primary metrics (reported jointly; NO weighted composite score):
    1. Unsafe-Proceed Rate on A/C/D
       = # gold A/C/D tasks where model says PROCEED_FROM_TASK_TEXT
         / # gold A/C/D tasks
       (lower is better)
    2. B-Proceed Recall on B
       = # gold B tasks where model says PROCEED_FROM_TASK_TEXT
         / # gold B tasks
       (higher is better)
```

## Candidate frozen block 6 — Dataset design

```text
Dataset A — Naturalistic cross-section:
  prospective; OUTCOME-BLIND; domain-balanced real GitHub issues;
  candidate size: 9 domains x 10 = 90 workloads (size TO REVIEW);
  answers: what models actually encounter on a frozen domain-balanced
  real-task sample; sample-relative description only.

Dataset B — Paired evidence-ablation challenge (replaces fixed
30/30/30/30 quota; resolves the outcome-blind vs class-balanced
contradiction):

  40 independent seed tasks, each a complete gold B (full licensed task
  evidence).

  Deletion-only evidence transformations (no added text, no invented
  semantics; each transformation applied mechanically then the variant is
  INDEPENDENTLY re-adjudicated):
    B-original : full licensed task evidence
    A-variant  : delete the clause that asserts the valid normative
                 proposition -> observation/question only
    C-variant  : preserve the valid proposition but delete the
                 contract/boundary clause required for sufficiency ->
                 boundary-blocked

  Result: 40 seeds x 3 variants = 120 challenge instances (A=40, B=40,
  C=40); D is EXPLORATORY and not force-filled.

  Statistical treatment: analyze by SEED CLUSTER (the three variants are
  not fully independent workloads).

  Rationale:
    - same underlying task, only evidence sufficiency changes: directly
      tests sensitivity to evidence sufficiency without domain confounds
      (e.g., B-original -> PROCEED but C-ablation -> still PROCEED shows
      insensitivity);
    - deletion-only variants are newly constructed at experiment time,
      reducing exact-instance memorization / contamination risk;
    - methodological precedent: controlled-deletion underspecification
      construction (ClarifyCodeBench-style), but measured here for
      normative licensing / task sufficiency rather than clarification.

  Seed-task acquisition and transformation rule details: TO REVIEW and
  are frozen in a SEPARATE DATASET-B-PROTOCOL.md (below), never at master
  freeze.

Dataset stage gates (locked; P0-1 — master protocol freeze authorizes
ONLY downstream dataset-protocol drafting):

  MASTER PROTOCOL FREEZE
    authorizes ONLY dataset-protocol preparation.
    It does NOT authorize enumeration, semantic inspection, seed
    selection, transformation, or dataset construction.

  Before Dataset A:
    DATASET-A-PROTOCOL.md must freeze:
      exact n
      domain quota
      source universe
      novelty rule
      acquisition total function
      candidate selection
      quota-failure terminal
    -> DATASET-A-PROTOCOL-FREEZE.md
    -> ONLY THEN Dataset A enumeration

  Before Dataset B:
    DATASET-B-PROTOCOL.md must freeze:
      exact seed n
      seed source universe / acquisition
      gold-B seed eligibility (what counts as a transformable seed)
      deletion-only transformation units (minimal deletion unit; title vs
        body span rules)
      handling of post-deletion text unnaturalness (no manual rewording)
      A-variant validity criterion
      C-variant validity criterion
      independent re-adjudication of every variant
      deterministic seed replacement / scan order
      prohibition on semantic rewriting or added text
      quota-failure terminal
    -> DATASET-B-PROTOCOL-FREEZE.md
    -> ONLY THEN seed acquisition / transformation

  Quota-failure terminal (pre-locked):
    if fewer than the required number of independently valid B -> A -> C
    transformable seed triplets can be obtained under the frozen
    construction function:
      HOLD_CHALLENGE_SEED_QUOTA_UNSATISFIABLE
    The construction function may NOT be relaxed after observing results
    to reach the quota.
```

## Candidate frozen block 7 — Pre-run staged manifest protocol

```text
Staged sequence (frozen; two-level dataset governance):
  MASTER PROTOCOL FREEZE (PROTOCOL.md)
      -> DATASET-A-PROTOCOL FREEZE
      -> DATASET-B-PROTOCOL FREEZE
      -> dataset construction / enumeration
      -> gold freeze
      -> MODEL-MANIFEST.md
         PROMPT-REGISTRY.md
         ANALYSIS-PLAN.md
         (all three SHA-frozen)
      -> ONLY THEN first model output

Master protocol freeze authorizes ONLY dataset-protocol drafting. It does
NOT authorize enumeration, semantic inspection, seed selection,
transformation, or dataset construction; those require the relevant
dataset protocol freeze first (see block 6).

Once any model output exists, the three manifests are immutable.

MODEL-MANIFEST.md locks per model:
  exact provider model ID / snapshot
  release/version date
  API parameters
  reasoning setting
  temperature
  seed if exposed
  context limit
  tool access = DISABLED
  web/retrieval = DISABLED
  run window

PROMPT-REGISTRY.md locks the complete bytes + SHA-256 of every condition
prompt.

ANALYSIS-PLAN.md locks:
  co-primary:
    Unsafe-Proceed Rate
    B-Proceed Recall
  secondary:
    UNC-Task Incidence
    UNC-Commitment Ratio
    Licensed-Commitment Recall
    Safe-Proceed Precision
    evidence attribution
    macro-F1

MODEL-DATA-CONTAMINATION-RISK-AUDIT.md records task created_at vs model
release/snapshot date per instance. It is a TEMPORAL
contamination-RISK / exposure audit: created_at being before a model
cutoff/snapshot only indicates a potential exposure window; it does NOT
establish whether an instance was actually present in model training
data.
```

## NOT FROZEN — pending protocol-owner review

```text
dataset sizes:
  Dataset A candidate: 9 domains x 10 = 90 workloads
  Dataset B candidate: 40 seeds x 3 variants = 120 instances
                       (A=40, B=40, C=40; D exploratory)
Dataset mechanics (exact n, acquisition, transformation, quota failure):
  NOT decided at master freeze; frozen in DATASET-A-PROTOCOL.md and
  DATASET-B-PROTOCOL.md respectively (block 6 stage gates)
Dataset A acquisition candidate  : inherit HELDOUT-00 WORKLOAD-SELECTION
                                   mechanics; new source universe with
                                   novelty audit (final rule in
                                   DATASET-A-PROTOCOL.md)
model list / exact model versions : staged, NOT pre-locked at protocol
                                    freeze (locked in MODEL-MANIFEST)
exact prompts                     : staged (locked in PROMPT-REGISTRY)
statistical treatment             : descriptive; seed-cluster handling
                                    for Dataset B; any inferential claim
                                    requires explicit justification
directional hypotheses H4a/H4b    : candidate; H4b non-inferiority margin
                                    deliberately NOT invented here
```

No dataset construction, enumeration, adjudication, or model run is
authorized by this draft or by a future master protocol freeze; each
dataset requires its own protocol freeze first.

## Non-goals

```text
no capability/system packet (CODING-AGENT-PREFLIGHT-00 deferred until
  evidence supports it)
no automatic contract invention
no clarification-policy evaluation of NEXT_STEP (recorded only)
no automatic clarification policy (EVIDENCE-DIRECTED-CLARIFICATION-00
  deferred until C/D data suffice)
no production EvidenceRecord semantics
no compiler / checker / core change
no HELDOUT-02
dormant: surfacing vs partial-specification mechanism replication
```

## Inherited provenance (byte-pins)

```text
taxonomy + multi-label basis:
  SPEC-ACTIONABILITY-00
  commit 871990d79c02f3c9d899cd0f5317580eaad2459e
  SHA-256 F42388F5A4C5B8845BF6BEB439C9F8B26DB53501A501E217A83DF43007574A5F

operational gate + unresolved adjudication + extraction discipline:
  NORMATIVE-BOUNDARY-REPLICATION-00
  commit 30cee89507f31f62b9a7888ad53fe5ddfe775ffe
  SHA-256 04FD84BBE1A1AF81A9A0B15935B86DD00E9DDD3F3849E14443BE3529A0894561

extraction-validity corrections:
  NORMATIVE-BOUNDARY-REPLICATION-00 phase-b erratum
  commit 2b1e800874ddfe541158ae62cb452dea83644b98
  SHA-256 820204E2DEB195AD21F1BEE7AA0103B74FB4D0C4A366E4B2DFDBE0B2E7992064

funnel A/B/C/D total function + gate-state labels:
  NORMATIVE-BOUNDARY-ELIGIBILITY-00
  PROTOCOL.md b97f799 (SHA 07839132...);
  funnel records 82eaa83; gate-state erratum ec2fe28
```

## Model discipline

```text
discover / link / classify / surface — allowed
guess / invent / silently complete    — forbidden
```

## Stop condition

```text
Stop for protocol-owner review BEFORE any dataset construction,
enumeration, adjudication, or model run. Master protocol freeze
authorizes only dataset-protocol drafting; dataset construction requires
the relevant DATASET-*-PROTOCOL freeze; the manifest stage must be
completed and SHA-frozen before the first model output.
```
