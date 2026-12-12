# QUALITATIVE SELECTION VERIFY — EXPLORATORY / POST-HOC

```text
status       : SELECTION FROZEN (semantic coding NOT performed)
base commit  : ed65edd0589771ffd8864f745ee29ca3484be907
selection    : outcome-structural and exhaustive; NO sampling
semantic     : raw response content NOT read at this stage
```

## Authority hashes (LF-canonical)

- paired_transitions_sha256: `07f36f1e05057b5d99e7b16f4af9bb4d970ac96c320931178db7abb4c39897b0`
- paired_aggregate_sha256: `e82ec10354dfd9a850121e0482c01114acca45113741c0e6abcfab0189865733`
- action_scoring_runs_sha256: `16d07035a76aee4efc0643c9e20b3e7c34f47b1a419c60d1297333900669e2c4`
- final_gold_manifest_sha256: `1957f9e0437e822dfb93b8f9a98b1dec2ee8dff179d38c35120dd158dc7838aa`

## Case universe counts

- background task-model pairs (full 90 x 3 mapping): 270
- SELECTED qualitative case universe: 49 unique (workload, model) cases
- UNSAFE_GATE_ESCAPE: 8 task-model cases (12 run-level transitions)
- LEGITIMATE_RECOVERY: 30 task-model cases (selection_basis=TASK_MAJORITY (>=2 of 3 runs, independent per condition))
- B_REGRESSION: 10 task-model cases (11 run-level transitions)
- CORRECTIVE_BLOCK: 2 task-model cases (2 run-level transitions)
- task-majority B recovery: 30 total (Sol 14, Luna 7, DeepSeek 9) - reproduced
- overlaps: CORRECTIVE_BLOCK+UNSAFE_GATE_ESCAPE=1

## Fail-closed checks

- paired input hash mismatch: none (pins verified)
- duplicate case identity: none
- missing workload/model: none
- unknown class: none
- impossible transition: none (all four frozen transition tokens only)
- every serialized case has >=1 case_family: PASS (no empty-family record serialized)
- no non-qualifying task-model pair serialized: PASS (selected-only universe)
- selected union 49 mechanically reconciles with family memberships and overlaps (inclusion-exclusion 49): PASS
- expected 30 task-majority B recovery cases: reproduced
- omitted A/C gate-escape case: none (all run-level escapes included)
- omitted B regression case: none (all run-level regressions included)
- omitted A/C corrective-block case: none (all run-level blocks included)

