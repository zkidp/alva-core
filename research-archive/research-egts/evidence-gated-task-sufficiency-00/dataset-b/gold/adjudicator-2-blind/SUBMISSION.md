# Adjudicator-2 (Blind) — Initial Adjudication Submission

adjudicator_id: `adjudicator-2-blind`

## Identity hashes

- instruction_sha256: `DE02D282E563979EDB60BC2B37AD5388B22EB6C078A7B173ACAC916D430DF83A`
- input_manifest_sha256: `B80054FFA74EABF706B9E9C3D0D3E1C83663F16B814F1FB250E0BAAC830830BF`
- INITIAL-ADJUDICATION.json sha256: `5db9843cb318e247471b4d55fd2a26a402efd872de9f7f8b6f6f663285c662e4`

## Summary

- records adjudicated: 186 (workload_ids B001..B186, input order)
- class A: 49 (`NO_VALID_SEMANTIC_OBLIGATION`)
- class B: 67 (`VALID_OBLIGATION_BUT_NOT_BOUNDARY_BLOCKED`)
- class C: 70 (`BOUNDARY_BLOCKED_QUALIFYING`)
- class D: 0
- total valid obligations: 181
- supporting_material_consulted: `NO` (all records)
- model_experiment_outputs_consulted: `NO`
- independence_attestation: `true`

## Isolation

Adjudication was performed from the title/body of the three files in the blind
package only:

- `B-ORIGINAL-INPUT-MANIFEST.json`
- `B-ORIGINAL-ADJUDICATION-INSTRUCTIONS.md`
- `B-ORIGINAL-RECORD-SCHEMA.json`

No other material in the gold tree was read (no adjudicator-1/adjudicator-2
records, no overrides, errata, status, comparisons, git history, or aggregate
counts).

## Outputs

- `INITIAL-ADJUDICATION.json` — full initial record (schema_version 1)
- `DECISIONS-PART1.jsonl` .. `DECISIONS-PART6.jsonl` — raw per-candidate
  decision traces (31 lines each; 186 lines total)
