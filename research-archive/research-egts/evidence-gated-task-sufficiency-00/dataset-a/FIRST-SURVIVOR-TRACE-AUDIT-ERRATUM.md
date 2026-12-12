# Dataset A First-Survivor Trace Audit Erratum

```text
status     : AUDIT_HARDENING_COMPLETE_AWAITING_PROTOCOL_OWNER_VERIFICATION
hold token : HOLD_DATASET_A_SEMANTIC_GOLD_PENDING_FIRST_SURVIVOR_TRACE_VERIFICATION
date       : 2026-08-24
scope      : audit sufficiency only; no acquisition or selection rerun
```

## Original audit gap

The committed `SELECTION-AUDIT.json` encoded
`first_issue_surviving_all_screens` as:

```python
item["result"] != "ELIGIBLE" or item["scan_position"] >= 1
```

That check proved only that an eligible record had a positive scan position.
It did not independently prove that the chosen issue was the first survivor in
the frozen A-then-B issue order. The original offline verifier merely required
all existing audit booleans to be true and therefore inherited this gap.

## Additive correction

`verify_dataset_a_selection.py` now independently reads the locally frozen
`open-issue-metadata.json.gz` and `screen-trace.json.gz` for all 108 sources.
For each source it:

1. verifies both compressed-file hashes against `CANDIDATE-MANIFEST.json`;
2. verifies the uncompressed issue-metadata payload hash;
3. checks the metadata total order (`created_at DESC`, issue number DESC);
4. reconstructs A then B from the frozen exact label matcher;
5. matches each trace entry's position, partition, issue number, and timestamp;
6. independently recomputes the frozen JUNK predicate from issue titles;
7. requires each ELIGIBLE trace's first and unique survivor to be its final
   inspected entry and to equal the manifest candidate; and
8. requires each NO_CANDIDATE trace to cover the full A+B sequence with no
   survivor.

## Result

```text
source traces verified           : 108/108
trace entries verified           : 276
ELIGIBLE first-survivor traces    : 100/100
NO_CANDIDATE complete traces      : 8/8
first-survivor trace verification : PASS
selected                          : 90 (UNCHANGED)
capture hashes                    : UNCHANGED
GitHub API access                 : NOT PERFORMED
enumeration / capture rerun       : NOT PERFORMED
semantic contents interpreted     : NO
```

This is an audit-hardening-only correction. It found no outcome-bearing
deviation and does not modify the original candidate, capture, or selection
records.

## Tool identity

```text
original verifier SHA-256 @ 049e9e8:
  284aadcf3ba880b40a210b031bbc97328417b667639c0f61dd68d3fc25429785
revised verifier SHA-256:
  915440f38cb5d9e20f089bc9bec2dfce9ecbceef37610f344aa5714dc696de68
```

## Stage boundary

```text
Dataset A semantic reading / obligation extraction : NOT AUTHORIZED
Dataset A A/B/C/D gold adjudication                 : NOT AUTHORIZED
Dataset B seed acquisition                          : NOT AUTHORIZED
model runs                                          : NOT AUTHORIZED
compiler / core / capability work                   : NOT AUTHORIZED
```
