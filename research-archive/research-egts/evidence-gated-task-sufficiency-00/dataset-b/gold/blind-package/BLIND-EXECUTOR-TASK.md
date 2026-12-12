# FRESH BLIND ADJUDICATOR-2 — Self-Contained Task

```text
authorization : B_ORIGINAL_FRESH_BLIND_SECOND_ADJUDICATION_AUTHORIZED
adjudicator   : adjudicator-2-blind
```

## Information isolation (MANDATORY)

This directory is your ENTIRE world. Read ONLY these three files:

```text
B-ORIGINAL-INPUT-MANIFEST.json          (186 records; authoritative
                                         title+body embedded)
B-ORIGINAL-ADJUDICATION-INSTRUCTIONS.md
B-ORIGINAL-RECORD-SCHEMA.json
```

You MUST NOT read, open, grep, or infer anything else:

```text
- nothing under dataset-b/gold/adjudicator-1
- nothing under dataset-b/gold/adjudicator-2
- no OVERRIDES*, no PRE-RESOLUTION-COMPARISON*, no *-ERRATUM*
- no STATUS.md, no git log / git show / commit messages
- no aggregate counts, no disagreement IDs, no hints about disputed
  records
```

You are the fresh BLIND second adjudicator. Independence is an
information-flow condition: your judgments must derive only from the
three files above.

## Task

Adjudicate ALL 186 candidates (workload_ids B001..B186) from the
authoritative title/body ONLY, exactly per
`B-ORIGINAL-ADJUDICATION-INSTRUCTIONS.md`:

```text
- candidate atomic obligations in authoritative order, each with exact
  evidence spans (source=title|body, exact_text), proposition, modality,
  validity (YES/NO/UNRESOLVED), validity_rule_trace
- valid_obligation_ids + valid_obligation_count
- per valid obligation: four-state gate trace
  (MISSING_TRIGGER / MISSING_DOMAIN_BOUNDARY / MISSING_STATE_SPACE /
   MISSING_API_CONTRACT = DETERMINATE_YES / DETERMINATE_NO /
   NOT_APPLICABLE / UNRESOLVED, with rationale per label)
- exactly one class A/B/C/D per the frozen total function
- decision_branch, supporting_material_consulted = "NO",
  adjudication_note
```

Title/body are the ONLY normative authority. Comments/repo/tests are
supporting-only. Preserve modality. Never invent. Do not consult any model
experiment outputs (none exist).

## Output

Write to:

```text
%USERPROFILE%\Desktop\alva-repos\alva-research\evidence-gated-task-sufficiency-00\dataset-b\gold\adjudicator-2-blind\
  INITIAL-ADJUDICATION.json
  SUBMISSION.md
  DECISIONS-PART1.jsonl .. DECISIONS-PART6.jsonl   (optional but
    recommended: your raw per-candidate decision traces, one JSON per
    line, 186 lines total, wid/class/obligations/gates/unresolved/branch/
    note)
```

`INITIAL-ADJUDICATION.json` must have:

```text
schema_version                 = 1
adjudicator_id                 = "adjudicator-2-blind"
instruction_sha256             = "DE02D282E563979EDB60BC2B37AD5388B22EB6C078A7B173ACAC916D430DF83A"
input_manifest_sha256          = "B80054FFA74EABF706B9E9C3D0D3E1C83663F16B814F1FB250E0BAAC830830BF"
independence_attestation       = true
model_experiment_outputs_consulted = "NO"
records                        = exactly 186, in B001..B186 order
```

Do NOT commit or push. Do NOT modify anything outside the
`adjudicator-2-blind` directory.

## Verification and report

After writing, run:

```text
python %USERPROFILE%\Desktop\alva-repos\alva-research\evidence-gated-task-sufficiency-00\dataset-b\gold\tools\validate_b_original.py %USERPROFILE%\Desktop\alva-repos\alva-research\evidence-gated-task-sufficiency-00\dataset-b\gold\adjudicator-2-blind\INITIAL-ADJUDICATION.json
```

It must print `validation=PASS`. Then report:

```text
- SHA-256 of your INITIAL-ADJUDICATION.json
- per-class counts (A/B/C/D)
- total valid obligation count
- confirmation that you read ONLY the three files in the blind package
```

Work until the files exist and validation passes. This is your entire task.
