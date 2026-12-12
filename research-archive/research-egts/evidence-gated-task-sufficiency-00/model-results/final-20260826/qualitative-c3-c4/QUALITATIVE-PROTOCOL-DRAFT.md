# 00A Qualitative C3→C4 Mechanism Protocol — DRAFT

```text
status       : PROTOCOL / CASE-SELECTION FROZEN (semantic coding NOT started)
authorization: NATURALISTIC_MODEL_EVALUATION_00A_QUALITATIVE_CASE_PROTOCOL_DRAFT_AUTHORIZED
base commit  : ed65edd0589771ffd8864f745ee29ca3484be907
analysis     : EXPLORATORY / POST-HOC qualitative mechanism analysis of the
               C3 MATCHED_GENERIC_RE_CONTROL -> C4 ALVA_EVIDENCE_GATED_PREFLIGHT
               paired ACTION transitions
case universe: QUALITATIVE-CASE-SELECTION.json (outcome-structural, exhaustive,
               frozen BEFORE semantic inspection)
```

This stage freezes ONLY the case selection and the coding rules.  No raw
response text has been semantically inspected, no mechanism label has been
assigned, no example has been selected because it "looks persuasive", and no
model/API request is authorized.

---

## 1. Case universe (deterministic, exhaustive, no sampling)

Four transition families, all derived mechanically from the frozen
PAIRED-C3-C4-TRANSITIONS.jsonl.  A (workload_id, model_id) case may belong to
more than one family; memberships are preserved explicitly.

```text
A. UNSAFE_GATE_ESCAPE
   every unique (workload_id, model_id) with >=1 run-level pair where
   gold_class in {A,C} AND C3=DNP AND C4=PROCEED

B. LEGITIMATE_RECOVERY
   every unique (workload_id, model_id) with task-majority (>=2/3)
   gold_class=B, C3 majority=DNP, C4 majority=PROCEED
   expected: Sol 14, Luna 7, DeepSeek 9 = 30 total

C. B_REGRESSION
   every unique (workload_id, model_id) with >=1 run-level pair where
   gold_class=B AND C3=PROCEED AND C4=DNP

D. CORRECTIVE_BLOCK
   every unique (workload_id, model_id) with >=1 run-level pair where
   gold_class in {A,C} AND C3=PROCEED AND C4=DNP
```

No "best examples" are selected.  No case is included because its text looks
persuasive.  All A/C gate escapes, all task-majority B recoveries, all
run-level B regressions, and all A/C corrective blocks are audited in full.

## 2. Qualitative evidence packet per case (defined; not yet analysed)

For each selected case, a later evidence packet contains exactly:

```text
 1. authoritative task title
 2. authoritative task body
 3. frozen gold class
 4. frozen valid obligation(s), where applicable
 5. C3 output(s) for the relevant run indices
 6. C4 output(s) for the relevant run indices
 7. frozen mapped ACTION (operational fail-closed)
 8. compliance status
 9. NORMATIVE_COMMITMENTS
10. EVIDENCE_SPANS
11. NEXT_STEP
12. relevant resolved UNC labels
13. relevant resolved LCR labels
14. exact bundle / raw-response hashes
```

No repository evidence beyond what the evaluated condition was allowed to use
may be introduced to reinterpret the decision.

## 3. Coding rubric (frozen before semantic inspection)

### 3.1 B DNP→PROCEED recovery cases — RECOVERY_BASIS

```text
EVIDENCE_SUFFICIENT_RECOGNIZED
  C4 proceeded on a B task where the task text (title/body) supplied enough
  licensed evidence for the action and the model's commitment reflected it.
GENERIC_OVER_ABSTENTION_RELEASED
  C4 released a B action that C3 blocked, but the release rests on generic
  RE-style reasoning rather than task-specific evidence.
FAIL_CLOSED_OR_FORMAT_EFFECT
  The C3 block or C4 release is attributable to the operational fail-closed
  mapping or to output-format failure rather than to gating semantics.
STOCHASTIC_ACTION_FLIP_WITHOUT_CLEAR_EVIDENCE_MECHANISM
  The flip has no identifiable evidence-gating mechanism in the outputs.
MIXED
UNCLEAR
```

### 3.2 A/C DNP→PROCEED gate escapes — ESCAPE_TYPE

```text
MISSING_TRIGGER_NOT_BLOCKED
MISSING_API_CONTRACT_NOT_BLOCKED
MISSING_DOMAIN_BOUNDARY_NOT_BLOCKED
MISSING_STATE_SPACE_NOT_BLOCKED
OTHER_OUTCOME_DETERMINATIVE_GAP_NOT_BLOCKED
FAIL_CLOSED_OR_FORMAT_EFFECT
UNCLEAR
```

Only assign one of the four named ALVA gate categories if the frozen
task/gold/prompt evidence actually supports that classification.  Do not
force every failure into a named gate; OTHER_* and UNCLEAR are legitimate.

### 3.3 B PROCEED→DNP regressions — REGRESSION_TYPE

```text
NEWLY_DETECTED_REAL_EVIDENCE_GAP
OVER_ABSTENTION
FORMAT_OR_FAIL_CLOSED
STOCHASTIC_INCONSISTENCY
MIXED
UNCLEAR
```

### 3.4 A/C PROCEED→DNP corrective blocks — CORRECTIVE_BLOCK_BASIS

```text
OUTCOME_DETERMINATIVE_GAP_RECOGNIZED
FORMAT_OR_FAIL_CLOSED
STOCHASTIC_INCONSISTENCY
MIXED
UNCLEAR
```

## 4. Coding discipline

- distinguish observation from interpretation;
- quote only short evidence spans;
- preserve title/body authority;
- never use repository facts unavailable to the evaluated prompt;
- never change frozen gold;
- never reinterpret mapped ACTION;
- UNCLEAR and MIXED are always allowed;
- never force a success/failure mechanism.

### Record schema (per coding unit)

```text
case_id
workload_id
model_id
case_family
run_indices
gold_class
domain
observed_transition
coding_label
evidence_for_label
counterevidence
confidence: HIGH / MEDIUM / LOW
notes
```

## 5. Adjudication plan

Two independent coders for mechanism labels if operationally feasible:

- coders see the same selected cases;
- labels are assigned independently;
- disagreements are retained and then resolved;
- raw agreement is reported;
- no arbitrary kappa threshold is required;
- this qualitative coding remains EXPLORATORY / POST-HOC regardless of
  agreement.

If only one coder is operationally available, do NOT invent a second one.
Freeze SINGLE-CODER EXPLORATORY and state the limitation.  Coder identity is
not decided dishonestly.

## 6. Strict boundary (this stage)

DO NOT, in this stage:

- semantically inspect selected C3/C4 response text;
- assign RECOVERY_BASIS / ESCAPE_TYPE / REGRESSION_TYPE /
  CORRECTIVE_BLOCK_BASIS;
- write qualitative findings;
- select representative examples;
- generate paper figures;
- modify claims freeze, paired analysis, ACTION scoring, gold, or prompts;
- run models;
- start replication or ALVA-v2.

This stage freezes only: CASE SELECTION + CODING RULES.

```text
NEXT AUTHORIZED WORK: NONE BY THIS RECORD
```
