# E3 feasibility evidence pack

Fill in as checks complete. Status legend: `PENDING` / `PASS` / `FAIL`.

## Identity

```text
PAPER / GOVERNANCE REPO (alva-research-private, exp3/granularity-feasibility)
  paper hardening baseline:      8d2f4c69a5095a94a1b5870f2aa290635d3d3f03
  feasibility-doc head:          016d34af83f9aabd4f7738845844fea70a16d3cc

IMPLEMENTATION REPO (alva-core, exp3/migrate-signature-feasibility)
  alva-core baseline:            05cd94a04499b7e7fd7ac467db268aabe99ed14e
  E3 implementation:             1fc2b7b20f2f8e850f1ede3e6890343d78c08059
  closure (scoping + GP suite):  64dd036ef19c6dfd6bfadaa3ccabd20e162684d1

git diff --name-status (05cd94a..64dd036): 17 changed files
  M alva/src/aep.rs, M alva/src/main.rs
  A tests/e3/golden_pair_test.py
  A tests/e3/fixtures/gp0{1..6}_*/ (six fixtures)
  (no changes to ast/air/check/codegen/s_expr/diag/manifest/project)
```

## Baseline tool surface (recorded 2026-08-26, alva-core HEAD at baseline)

41 public operations (`spec("...")` entries in `alva/src/aep.rs`):

```text
abort_transaction, add_call_arg, add_cap, add_field, add_function,
add_param, add_record_field, append_step, applicable_operations,
begin_transaction, change_field, check_transaction, commit_transaction,
construct_expression, create_binary, create_binding, create_block,
create_call, create_if, create_literal, create_query, create_reference,
describe_capability, describe_construction, describe_operation,
inspect_body, inspect_change_impact, inspect_entity, inspect_function,
inspect_module, inspect_project, inspect_schema_gaps, inspect_test,
list_candidates, list_capabilities, preview_semantic_diff, rename_entity,
replace_expression, resolve_entity, set_effect, update_record_fields
```

The LOW/HIGH tool-surface checks must show exactly **+1** (the gated
compound operation) and nothing else, in BOTH the source registry and the
runtime exposed surface. Runtime baseline counts hold GATE_A1 constant:
static registry 41 (39 + 2 A1-gated); with A1 on, LOW surface = 41.

## A. Code purity

| Check | Status | Evidence |
|---|---|---|
| forbidden-path diff (`ast/check/codegen/s_expr/diag/manifest/project/air`) | **PASS** | `05cd94a..64dd036`: CLEAN (17 changed files, none forbidden) |
| SOURCE REGISTRY: exactly +1 gated spec, nothing removed | **PASS** | 41 -> 42 specs; added exactly `migrate_signature` (gated), removed none |
| RUNTIME EXPOSED SURFACE: gate OFF=41 / ON=42, added exactly `migrate_signature` | **PASS** | `cargo test e3_tool_surface`: 1 passed |
| compound handler uses existing EditSession APIs only | **PASS** | code review + `HIGH-IMPLEMENTATION-DECLARATION.md` (signed 2026-08-26) |

## B. Information purity

| Check | Status | Evidence |
|---|---|---|
| SEMANTIC CAPABILITY PARITY declaration | **PASS** | `SEMANTIC-CAPABILITY-PARITY.md` (signed 2026-08-26; mapping verified against the golden-pair LOW arm) |
| no private-table access / no task-specific logic | **PASS** | code review + declaration |

## C. Golden-pair equivalence

| Layer | Status | Evidence |
|---|---|---|
| success: same final graph / revision digest | **PASS** | GP01-GP06 final semantic hashes identical; entity heads match (dict equality) |
| validation: same checker result / diagnostics / commit admissibility | **PASS** | check ok + commit ok in both arms |
| failure: same restrictions on invalid / ambiguous inputs | **PASS** | unknown entity and bad literal rejected in both arms |
| commit comparison | **PASS** | commit revision equal; gate-OFF inertness verified |
| coverage vs GOLDEN-PAIR-SPEC | **PASS** | GP01 one caller; GP02 many callers; GP03 zero callers; GP04 nested; GP05 cross-module; GP06 duplicate names (untouched module verified); GP07 invalid entity; GP08 invalid type/value |

## E. Primary endpoint classifier (frozen before task authoring)

| Item | Status | Evidence |
|---|---|---|
| churn classifier mechanized + frozen draft | **PASS** | `CHURN-CLASSIFIER.md` v1 + `scripts/churn_classifier.py` (self-test PASS; 42-tool classification) |

## D. Working tree

```text
alva-core (exp3/migrate-signature-feasibility @ 64dd036): clean
alva-research-private (exp3/granularity-feasibility): clean after this commit
regression: cargo test 25/25 PASS; tests/air/air_test.py ALL PASS
```

## Gate verdict

```text
All four gates are GREEN:
  runtime tool surface 41 -> 42 exactly        PASS
  LOW-public semantic capability parity        PASS
  golden-pair equivalence (GP01-GP08)          PASS
  forbidden semantic paths zero diff           PASS

A/B closure complete. C (fresh-task authoring) may start: matched/neutral
tasks + hidden verifier qualification, then SESOI -> n freeze -> final
preregistration -> no-model rehearsal -> formal model runs (still NOT
authorized yet). Primary-endpoint churn classifier is frozen (v1).
```
