# Dataset B B-original Third Adjudication / Frozen Consensus Instructions

```text
authorization : B_ORIGINAL_THIRD_RESOLUTION_AUTHORIZED
scope         : resolve every workload in PRE-RESOLUTION-COMPARISON-BLIND.json
count         : 186 workloads
```

## Inputs (ONLY these)

```text
B-ORIGINAL-INPUT-MANIFEST.json
B-ORIGINAL-ADJUDICATION-INSTRUCTIONS.md
adjudicator-1/INITIAL-ADJUDICATION.json
adjudicator-2-blind/INITIAL-ADJUDICATION.json
PRE-RESOLUTION-COMPARISON-BLIND.json
```

## Forbidden inputs

```text
adjudicator-2/ (old within-executor record)
adjudicator-2/OVERRIDES.jsonl
PRE-RESOLUTION-COMPARISON.json (old comparison)
any model experiment outputs
repository / comments / tests / supporting material
```

The old adjudicator-2 and old comparison are historical provenance only.

## Task

For EVERY workload (186/186), independently apply the same title/body
authority, VALID_SEMANTIC_OBLIGATION rules 1–6, the four independent gate
states, C precedence, and the A/B/C/D total function. Resolve EVERY
disagreement dimension, including:

```text
candidate obligation existence
validity
valid_obligation_count
gate states
class
```

`valid_obligation_count` is transformability-critical (EXACTLY ONE O*
derives from the frozen B-original gold); it MUST be resolved per record,
not inferred.

For candidate-obligation disagreements, output ONE frozen canonical
semantic record: authoritative exact evidence spans (source=title|body,
exact_text), final proposition, modality, validity, and rule trace. The
comparison's detailed disagreement flags are INPUT; final gold is decided
from authoritative title/body + frozen rules, not by string equality or
voting.

## Disposition

```text
resolution_disposition :
  ADOPT_ADJUDICATOR_1
  ADOPT_ADJUDICATOR_2_BLIND
  THIRD_SYNTHESIS
```

You may adopt adjudicator 1, adopt adjudicator 2-blind, or produce a third
synthesis, but the final record must be justified from authoritative
title/body and the frozen rules — never by voting.

## Output

Produce `resolver/RESOLUTION-RECORDS.json` with exactly 186 records in
input order. Each item must contain:

```text
- the complete final per-workload record in the same field format required
  by B-ORIGINAL-ADJUDICATION-INSTRUCTIONS.md (candidate_obligations with
  spans, valid_obligation_ids, valid_obligation_count, gate_traces,
  unresolved_outcome_changing_judgments, class, class_name,
  decision_branch, supporting_material_consulted="NO", adjudication_note);
- initial_adjudicator_1_class
- initial_adjudicator_2_blind_class
- disagreement_dimensions (exactly matching the comparison record)
- resolution_disposition
- resolution_basis
```

Do not modify either initial record. Preserve exact evidence spans,
modality, and alternative-remedy structure.

Also write `resolver/SUBMISSION.md` with final class counts, disposition
counts, 186/186 attestation, and the SHA-256 of RESOLUTION-RECORDS.json.

The low pre-resolution agreement (kappa 0.4164) is a permanent measurement;
it is NOT erased or replaced by consensus. Do not attempt to converge
toward either adjudicator.
