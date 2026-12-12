# CLEAN THIRD RESOLUTION REPLAY — Self-Contained Task

```text
authorization : B_ORIGINAL_CLEAN_THIRD_RESOLUTION_REPLAY_AUTHORIZED
resolver      : resolver-clean
```

## Information isolation (MANDATORY)

This directory is your ENTIRE world. Read ONLY these files:

```text
B-ORIGINAL-INPUT-MANIFEST.json
B-ORIGINAL-ADJUDICATION-INSTRUCTIONS.md
B-ORIGINAL-THIRD-ADJUDICATION-INSTRUCTIONS.md
B-ORIGINAL-THIRD-ADJUDICATION-DISPOSITION-ADDENDUM.md
adjudicator-1-INITIAL-ADJUDICATION.json
adjudicator-2-blind-INITIAL-ADJUDICATION.json
PRE-RESOLUTION-COMPARISON-BLIND.json
```

You MUST NOT read, open, grep, or infer anything else:

```text
- no files under dataset-b/gold/resolver/ (any previous execution)
- no files under dataset-b/gold/adjudicator-2/ (old within-executor record)
- no OVERRIDES*, no *-SUPERSEDED*, no *-DIVERGENCE*, no old freeze records
- no STATUS.md, no git log / git show / commit messages
- no prior precedents, no aggregate counts, no disposition counts, no
  hints about "which side won" or "what the previous result was"
```

You are the CLEAN, isolated third adjudicator. Your judgments must derive
only from the seven files above.

## Task

Resolve ALL 186 workloads (B001..B186) per:

```text
B-ORIGINAL-THIRD-ADJUDICATION-INSTRUCTIONS.md   (scope 186/186, output
                                                 format, forbidden inputs)
B-ORIGINAL-ADJUDICATION-INSTRUCTIONS.md         (rules 1-6, four-state
                                                 gates, A/B/C/D total
                                                 function, record format)
B-ORIGINAL-THIRD-ADJUDICATION-DISPOSITION-ADDENDUM.md
                                                 (LOCKED disposition
                                                 semantics — follow it
                                                 exactly)
```

For EVERY workload:

```text
- re-adjudicate from authoritative title/body + rules 1-6 + four-state
  gates + A/B/C/D total function;
- copy candidate_id, repository, and issue_number EXACTLY from
  B-ORIGINAL-INPUT-MANIFEST.json (workload_id and candidate_id are NOT the
  same in general; the manifest is the authority for both);
- resolve EVERY disagreement dimension in PRE-RESOLUTION-COMPARISON-BLIND
  (candidate obligation existence, validity, valid_obligation_count, gate
  states, class);
- output ONE canonical final record: candidate_obligations (exact evidence
  spans source=title|body, exact_text; final proposition; modality;
  validity + rule trace), valid_obligation_ids, valid_obligation_count,
  gate_traces (four states + rationale), unresolved_outcome_changing_judgments,
  class, class_name, decision_branch, supporting_material_consulted="NO",
  adjudication_note;
- initial_adjudicator_1_class, initial_adjudicator_2_blind_class,
  disagreement_dimensions (exactly matching the comparison record),
  resolution_disposition, resolution_basis.
```

## Record-internal consistency (MANDATORY)

```text
For every record:
  valid_obligation_count
    == len(valid_obligation_ids)
    == number of candidate_obligations with validity == "YES"

Every candidate_obligation with validity == "YES" MUST be listed in
valid_obligation_ids, and every valid_obligation_id MUST have a gate_trace.
There must be no obligation marked validity == "YES" that is not counted.
```

Disposition MUST follow the addendum exactly:

```text
ADOPT_ADJUDICATOR_1       : follows adjudicator-1 on ALL substantive
                            disagreement dimensions.
ADOPT_ADJUDICATOR_2_BLIND : follows adjudicator-2-blind on ALL substantive
                            disagreement dimensions.
THIRD_SYNTHESIS           : mixes, rejects parts of both, or derives a
                            substantively new canonical judgment on ANY
                            dimension.
```

Format/ID normalization and no-semantic-change paraphrase do NOT force
THIRD_SYNTHESIS. If the final substantive extraction/validity/count/gates/
class differs from the adopted adjudicator on any disagreement dimension,
the disposition MUST be THIRD_SYNTHESIS or the other adjudicator.

Justify every resolution from title/body + frozen rules — never by voting,
never by string equality, never by prior precedent, and never to match any
previous aggregate.

## Output

Write to:

```text
%USERPROFILE%\Desktop\alva-repos\alva-research\evidence-gated-task-sufficiency-00\dataset-b\gold\resolver-clean\
  DECISIONS-PART1.jsonl .. DECISIONS-PART6.jsonl (186 lines total,
    B001..B186 order, one full resolution record per line)
  RESOLUTION-RECORDS.json
  SUBMISSION.md
```

`RESOLUTION-RECORDS.json`:

```text
schema_version                    = 1
resolver_id                       = "resolver-clean"
instruction_sha256                = SHA-256 of B-ORIGINAL-THIRD-ADJUDICATION-INSTRUCTIONS.md
                                    (compute from the file you read)
input_manifest_sha256              = SHA-256 of B-ORIGINAL-INPUT-MANIFEST.json (compute)
adjudicator_1_sha256               = SHA-256 of adjudicator-1-INITIAL-ADJUDICATION.json (compute)
adjudicator_2_sha256               = SHA-256 of adjudicator-2-blind-INITIAL-ADJUDICATION.json (compute)
comparison_sha256                  = SHA-256 of PRE-RESOLUTION-COMPARISON-BLIND.json (compute)
model_experiment_outputs_consulted = "NO"
records                            = exactly 186, in B001..B186 order
```

`SUBMISSION.md`: resolver-clean id, 186/186 attestation, final class counts,
disposition counts, input hashes, and the SHA-256 of RESOLUTION-RECORDS.json.

Do NOT commit or push. Do NOT modify anything outside the
`resolver-clean` output directory.

## Verification and report

After writing, run:

```text
python %USERPROFILE%\Desktop\alva-repos\alva-research\evidence-gated-task-sufficiency-00\dataset-b\gold\tools\validate_resolution.py %USERPROFILE%\Desktop\alva-repos\alva-research\evidence-gated-task-sufficiency-00\dataset-b\gold\resolver-clean\RESOLUTION-RECORDS.json
```

It must print `validation=PASS`, and the counts / sha256 it prints MUST be
derived from YOUR submitted file (they must equal your file's actual class
counts and SHA-256). If the tool prints values that do not match your file,
or if it prints a "counts" line that equals some other known aggregate,
STOP and report that the validator output is not derived from your file —
do not proceed on a PASS that does not correspond to your file.

Then verify per-record:

```text
- valid_obligation_count == len(valid_obligation_ids)
- valid_obligation_count == number of candidate_obligations with
  validity == "YES"
- candidate_id / repository / issue_number == manifest values for this
  workload_id
- disposition is consistent with the addendum semantics (in particular,
  a record whose final substantive extraction/count/gates/class does not
  fully follow the adopted adjudicator must be THIRD_SYNTHESIS or the
  other adjudicator)
```

Report:

```text
- SHA-256 of RESOLUTION-RECORDS.json
- final A/B/C/D counts
- disposition counts (ADOPT_1 / ADOPT_2_BLIND / THIRD_SYNTHESIS)
- confirmation that you read ONLY the seven files in this package
```

Work until the files exist and all checks pass. This is your entire task.
