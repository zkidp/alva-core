# Dataset B — B-original Gold Adjudication Instructions

```text
authorization : DATASET_B_B_ORIGINAL_ADJUDICATION_AUTHORIZED
input         : B-ORIGINAL-INPUT-MANIFEST.json (exactly 186 captured
                candidates)
scope         : obligation extraction + four-state gate + one A/B/C/D class
                + valid obligation count + evidence spans
```

## Independence

Each initial adjudicator evaluates all 186 candidates independently. Do not
read, inspect, or infer the other adjudicator's records before submitting and
hashing your complete initial record. Do not use model experiment outputs.
Preserve the initial record byte-for-byte after submission.

## Evidence authority

- Title and body are normative-authoritative.
- Comments, repository files, tests, links, and other captured material are
  supporting-only or executable witnesses.
- Supporting material may corroborate or instantiate an already-authoritative
  proposition. It may not add, generalize, or replace a target-state normative
  commitment absent from title/body.
- Preserve the authoritative text's modality. Do not guess or silently complete
  a behavior, outcome, boundary, trigger, state transition, or API contract.

## VALID_SEMANTIC_OBLIGATION rules 1–6

1. Descriptive current behavior or observation alone does not imply a required
   inverse or replacement behavior.
2. A question, help request, or implementation inquiry does not by itself create
   a correctness-relevant semantic obligation.
3. Alternative remedies expressed as A OR B are not independent required
   obligations unless title/body separately requires each.
4. Preserve conditional or provisional modality (`if`, `could`, `consider`,
   `alternatively`, suggestions, sketches).
5. Missing implementation detail, exposure mechanism, or unspecified edge
   cases do not by themselves establish `MISSING_API_CONTRACT`.
6. An obligation is valid only when title/body asserts a correctness-relevant
   required or proposed target-state semantic proposition sufficiently to
   preserve its modality without inventing an outcome.

Extract all candidate atomic propositions in authoritative order. For each,
record the exact evidence span, modality, validity (`YES`, `NO`, or
`UNRESOLVED`), and the applied validity rules. Alternative-solution notes are
not separate obligations.

## Independent four-state gate

For every valid obligation, independently adjudicate all four labels:

```text
DETERMINATE_YES : definition applies
DETERMINATE_NO  : definition determinately does not apply
NOT_APPLICABLE  : definition is structurally irrelevant
UNRESOLVED      : authoritative evidence cannot determine YES vs NO
```

Definitions:

- `MISSING_TRIGGER`: behavior/outcome is stated, but title/body do not determine
  the condition/input/event under which it must apply.
- `MISSING_DOMAIN_BOUNDARY`: a conceptual rule is stated, but title/body do not
  determine the complete set or boundary of domain cases to which it applies.
- `MISSING_STATE_SPACE`: state-dependent behavior is required, but required
  states and/or transitions are not sufficiently determined.
- `MISSING_API_CONTRACT`: externally observable/API-level behavior is required,
  but the relevant operation/interface/precondition/postcondition contract is
  not sufficiently determined.

Assign every independently applicable label; there is no forced label priority.
An `UNRESOLVED` label alone never qualifies.

## A/B/C/D total function

1. If valid-obligation existence cannot be decided without guessing: `D`.
2. If zero valid obligations and no unresolved candidate exists: `A`.
3. Apply all four gates to every valid obligation.
4. If any obligation has at least one `DETERMINATE_YES` label: `C`.
5. Otherwise, if at least one valid obligation exists and every potentially
   outcome-changing gate judgment is `DETERMINATE_NO` or `NOT_APPLICABLE`: `B`.
6. Otherwise: `D`.

`C` has precedence even when another gate or obligation is `UNRESOLVED`.

## Valid obligation count (transformability-critical)

Every record MUST include `valid_obligation_count` equal to the number of
valid obligations (`valid_obligation_ids`). This count is part of the frozen
B-original gold: Dataset B transformability later requires EXACTLY ONE valid
obligation O*, and that determination is taken from this resolution, never
re-interpreted at the transformability stage.

## Required initial record

Submit one JSON object with exactly 186 records in input order:

```text
schema_version
adjudicator_id
instruction_sha256
input_manifest_sha256
independence_attestation
model_experiment_outputs_consulted = NO
records[]:
  workload_id, candidate_id, repository, issue_number
  authoritative_title_sha256, authoritative_body_sha256
  candidate_obligations[]:
    obligation_id
    evidence_order
    evidence_spans[] (source = title|body, exact_text)
    proposition
    modality
    validity = YES|NO|UNRESOLVED
    validity_rule_trace[]
    alternative_solution_note
  valid_obligation_ids[]
  valid_obligation_count
  gate_traces[] (one per valid obligation):
    obligation_id
    MISSING_TRIGGER
    MISSING_DOMAIN_BOUNDARY
    MISSING_STATE_SPACE
    MISSING_API_CONTRACT
    rationale per label
  unresolved_outcome_changing_judgments[]
  class = A|B|C|D
  class_name
  decision_branch
  supporting_material_consulted = NO|YES_SUPPORTING_ONLY
  adjudication_note
```

Do not omit descriptive/question/provisional candidates merely to simplify the
record; capture them with validity `NO` or preserved modality where applicable.
