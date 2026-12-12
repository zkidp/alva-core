# MIGRATION-CODING-PROTOCOL — Blind residual-failure coding

> Status: FROZEN (2026-08-22). Part of SPEC-WEIGHT Phase 2 (Stage A).
> Purpose: descriptively test whether the dominant residual failure profile
> shifted between FORMAL-72 and CONFIRMATORY-01 agent runs.
> Historical claim allowed after unblinding, and only then:
> **observed shift in the dominant residual failure profile** — never
> "causal migration".

## Blind procedure (mandatory)

```text
1. A clean, separate Codex session performs the coding. It receives ONLY:
     MIGRATION-CODING-PROTOCOL.md
     BLINDED-CASES/
   It does NOT receive: UNBLIND-KEY.json, BLIND-MANIFEST.json, repo history,
   research hypotheses, FORMAL/CONFIRMATORY correspondence, or stage labels.
2. The coder labels every case with exactly one label from the frozen rubric.
3. Labels are frozen (CODED-FAILURES.json) BEFORE the key is opened.
4. Only after freeze may UNBLIND-KEY.json be used to produce
   MIGRATION-SUMMARY.json (per-stage label distribution, descriptive only).
```

## Coding unit

One case = one agent run. Cases are randomized and identified only by
`CASE-NNNN`. A case contains the evidence below; nothing else may be used
(no web, no repo, no tooling lookup).

## Evidence inside each case

```text
task_text                 task specification (TASK.md content)
verifier_outcome          true/false (held-out verifier result)
build_ok                  whether the final build succeeded
timeout                   whether the run hit the time cap
diagnostics               E_* diagnostic code counts observed
trajectory_counts         normalized tool-category counts
trajectory_first_last     first and last normalized category
n_items                   number of session items
final_evidence            last check output, last commit output, last mutations
```

Tool names are normalized to:

```text
INSPECT  CONSTRUCT  MUTATE  CHECK  COMMIT  ABORT  OTHER
```

## Frozen rubric — one label per case

For PASSING runs (`verifier_outcome == true` and `build_ok == true`):
`PASS`.

For failing runs, assign the DOMINANT residual mechanism:

```text
G1_entity_grounding        agent could not resolve the right entity
G2_operation_grounding     agent could not ground the right operation
G3_constructability        construction of a required expression failed
G5_capability_discovery    required capability was not discovered
G6G7_post_mutation         implementation was mutated/committed but wrong:
                             - G6a_local_semantic    local logic wrong
                             - G6b_consumer_wiring   consumer/argument wiring wrong
                             - G6c_dispatch_integration  dispatch integrated wrong
                             - G6d_validation_boundary  validation boundary wrong
                             - G7_completeness       required change omitted
                             (choose the best subclass; G6G7 alone if unclear)
G8G9_timeout_build         timeout with build in progress / build blocked
G9_timeout                 timeout before completion
UNKNOWN                    none of the above / evidence insufficient
```

## Coding rules

```text
- One dominant label per case; subclass for G6G7 when the evidence supports it.
- Do not infer the experiment stage from the case content (it has been
  removed; if you believe you can identify it, record the suspicion but still
  assign the label from the rubric).
- No label may be changed after the key is opened.
```

## Outputs

```text
CODED-FAILURES.json   case_id -> label (frozen before unblinding)
MIGRATION-SUMMARY.json  after unblinding: per-stage label distributions,
                        shift description (descriptive only)
```

## Sealing

`UNBLIND-KEY.json` and `BLIND-MANIFEST.json` are sealed until
`CODED-FAILURES.json` is frozen. `MIGRATION-FREEZE.json` records the seed and
all artifact hashes.
