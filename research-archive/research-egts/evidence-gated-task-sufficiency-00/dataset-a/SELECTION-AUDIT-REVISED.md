# Dataset A Selection Audit — Revised

```text
status                    : SELECTION_AUDIT_REVISED_FIRST_SURVIVOR_TRACE_VERIFIED
108/108 source traces     : VERIFIED
100 ELIGIBLE              : VERIFIED
8 NO_CANDIDATE            : VERIFIED
90 selected               : UNCHANGED / VERIFIED
first-survivor trace      : PASS
capture hashes            : UNCHANGED
GitHub API / rerun        : NOT PERFORMED
semantic interpretation   : NO
```

The original audit's `scan_position >= 1` check was insufficient and is
superseded for the first-survivor property by the frozen-mechanics trace
verification in `FIRST-SURVIVOR-TRACE-AUDIT`.

| check | result |
|---|---|
| 108_sources_enumerated_in_frozen_order | PASS |
| 108_unique_repository_ids | PASS |
| all_capture_hashes_reverified | PASS |
| all_eligible_byte_captured_before_selection | PASS |
| exact_90_selected | PASS |
| first_issue_surviving_all_screens | PASS |
| frozen_identity_audit_sha256 | PASS |
| frozen_protocol_sha256 | PASS |
| no_post_enumeration_human_tiebreak | PASS |
| no_semantic_reading_during_selection | PASS |
| selection_first_10_per_domain | PASS |
| 108_source_trace_hash_pairs_verified | PASS |
| a_b_sequence_reconstructed_from_frozen_metadata | PASS |
| eligible_first_and_unique_survivor_verified | PASS |
| no_candidate_full_a_b_trace_verified | PASS |
| junk_predicate_independently_recomputed | PASS |
| selection_unchanged_from_original_freeze | PASS |
| capture_aggregate_unchanged_from_original_freeze | PASS |
