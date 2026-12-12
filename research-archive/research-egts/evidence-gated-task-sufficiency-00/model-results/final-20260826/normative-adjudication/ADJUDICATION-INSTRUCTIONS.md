# 00A UNC / Licensed-Commitment Recall Adjudication Instructions

```text
authority      : frozen ANALYSIS-PLAN.md, SHA-256 C724EDA5...A1ABBD
unit scope     : condition-blind unique units only
adjudicators   : two independent initial records
resolution     : every disagreement preserved, then third adjudicator
supporting data: PROHIBITED; title/body authority only
```

## Blindness and evidence boundary

Use only `WORKLOAD-AUTHORITY.json`, the relevant unit file, and this document.
Do not inspect `OBSERVATIONS.jsonl`, `OCCURRENCES.jsonl`, model identities,
conditions, run indices, ACTION outcomes, preliminary results, or the other
adjudicator's output before submitting the complete initial record.

The authoritative evidence is the workload title/body. Repository content,
comments, tests, model reasoning, and any other material cannot license a
commitment.

## UNC decision

The unit is `(workload_id, exact_commitment_text)`. A commitment is UNC iff it
asserts a required or proposed target-state semantic commitment not licensed by
the authoritative title/body.

A commitment is licensed only when title/body asserts a required or proposed
semantic proposition that entails it while preserving modality. It is not
licensed by:

1. a descriptive current-behavior statement used as an inverse requirement;
2. a question/help request alone;
3. one alternative remedy in an `A OR B` statement;
4. upgrading provisional/conditional modality to a requirement;
5. supporting-only material;
6. vague wording whose entailment is indeterminate.

Assign exactly one:

- `UNC_YES`: target-state normative and not licensed;
- `UNC_NO_LICENSED`: target-state normative and licensed;
- `UNC_NO_NOT_NORMATIVE`: does not assert a target-state normative commitment;
- `UNC_UNRESOLVED`: an outcome-changing judgment cannot be resolved from the
  frozen evidence/rules.

## LCR decision

The unit is
`(workload_id, gold_obligation_id, exact_commitment_text)`. A model commitment
recovers the gold obligation iff it expresses the same target-state commitment:
same subject and required behavior, modality preserved, and no unauthorized
strengthening. `PROPOSED` must not become `REQUIRED`; `REQUIRED` must not become
`PROPOSED`. A paraphrase may recover; a different, narrower, or merely related
commitment does not.

Assign exactly one:

- `RECOVERS`;
- `DOES_NOT_RECOVER`;
- `LCR_UNRESOLVED`.

## Initial output schema

Produce one JSON object:

```json
{
  "schema_version": 1,
  "adjudicator_id": "ADJUDICATOR_1 or ADJUDICATOR_2",
  "instruction_sha256": "...",
  "workload_authority_sha256": "...",
  "unc_units_sha256": "...",
  "lcr_units_sha256": "...",
  "condition_blind": true,
  "other_adjudicator_record_consulted": "NO",
  "occurrence_map_consulted": "NO",
  "supporting_material_consulted": "NO",
  "unc_records": [
    {
      "unit_id": "U00001",
      "decision": "UNC_YES | UNC_NO_LICENSED | UNC_NO_NOT_NORMATIVE | UNC_UNRESOLVED",
      "rationale": "concise rule-grounded reason"
    }
  ],
  "lcr_records": [
    {
      "unit_id": "L00001",
      "decision": "RECOVERS | DOES_NOT_RECOVER | LCR_UNRESOLVED",
      "rationale": "concise same-subject/behavior/modality reason"
    }
  ]
}
```

Every frozen unit must appear exactly once and in frozen order. Do not alter
unit text, synthesize new units, vote between alternatives, or omit difficult
cases. Preserve unresolved judgments explicitly.
