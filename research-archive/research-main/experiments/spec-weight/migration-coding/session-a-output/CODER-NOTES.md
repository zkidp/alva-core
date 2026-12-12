# CODER-NOTES — Blind residual-failure coding, Session A

## Blinding and scope

- This session received ONLY: `MIGRATION-CODING-PROTOCOL.md`, `BLIND-MANIFEST.json`, and
  `BLINDED-CASES/` (136 packets). No unblinding key, repository, stage identity, run ID,
  chronology, or research hypothesis was consulted.
- No evidence outside the blinded packet directory was used. No stage/arm/chronology
  reconstruction was attempted. Task identifiers such as `T13_SCENARIO` / `H01_SCENARIO`
  were treated only as scenario names inside the packet evidence.
- The rubric was not modified and no new failure classes were created.

## Labels used (frozen rubric, one label per case)

| Label | Meaning applied in this session |
|---|---|
| `PASS` | `verifier_outcome == true` and `build_ok == true` |
| `G8G9_timeout_build` | `timeout == true` with build failing/blocked at timeout |
| `G9_timeout` | `timeout == true` with build OK but task not completed at timeout |
| `G3_constructability` | required expression/type change could not be constructed (final mutation failed; required change absent) |
| `G5_capability_discovery` | required capability (e.g., `fs.sha256` extern) could not be integrated; dominant `E_AEP_UNKNOWN_TOOL` |
| `G6G7` family | implementation was mutated and compiled, but held-out verifier failed (post-mutation wrongness) |
| `UNKNOWN` | evidence insufficient (task-language "INSUFFICIENT_EVIDENCE" maps to the rubric's evidence-insufficient label `UNKNOWN`) |

## Decision procedure (applied identically to every packet)

1. **PASS gate.** If `verifier_outcome == true` and `build_ok == true` → `PASS`.
2. **Timeout gate.** If `timeout == true`:
   - `build_ok == false` → `G8G9_timeout_build` (build in progress/blocked at the cap).
   - `build_ok == true` → `G9_timeout` (task incomplete when the cap hit).
3. **Post-mutation gate (non-timeout failures).** All remaining packets had `build_ok == true`
   and successful final mutations with a passing final check; the held-out verifier still
   failed. These are residual semantic failures of an implemented-but-wrong change →
   `G6G7_post_mutation` family, subclassed as below.
4. **Outliers.** If the final mutation failed on the required target or a required capability
   was never successfully integrated, the dominant mechanism was coded as `G3_constructability`
   or `G5_capability_discovery` instead of the `G6G7` family.

## Subclass heuristics (G6G7 family)

- `G6a_local_semantic` — wrong local computation (aggregation, projection, derived values,
  ordering); evidence: expression edits at `value`/`body` positions on the computation,
  no cross-consumer wiring observed.
- `G6b_consumer_wiring` — consumer/call-site/argument wiring wrong; evidence: `add_call_arg`,
  call-site argument edits, shared-rule reuse across consumers.
- `G6c_dispatch_integration` — dispatch of policies/variants/status classes wrong; evidence:
  policy/variant/status scenario errors (`E_H01_POLICY`, `E_H02_*`, `E_H07_*`) plus branch
  (`position=else`) and variant-adding mutations.
- `G6d_validation_boundary` — validation/error boundary wrong (state-machine invariants,
  error-text taxonomy, preconditions, persistence parsing, selective recovery); evidence:
  `E_H06_*`, `E_H09_*`, `E_H10_*`, `E_T07_*`, `E_T11_*`, `E_T16_*` scenario errors.
- `G7_completeness` — a required piece of the change was omitted/not completed; evidence:
  required new API never observed in the final mutation window, or the old public API was
  retained instead of removed.
- `G6G7` (no subclass) — post-mutation wrongness is established but the packet does not
  distinguish among subclasses. Used for the six public-function-rename cases where only a
  `rename_entity` mutation is visible and the verifier's public-interface requirement fails
  for an unobservable reason (old export retained vs. new export not externally bindable).

## Caveats and anomalies

- **`last_mutations` is a short window** (≤6 entries). Absence of an operation in the window
  (e.g., `extended_total`) is suggestive but not conclusive evidence of omission; such cases
  were coded `G7_completeness` at low confidence.
- **CASE-0135** reports `build_ok == true` but the final check output fails
  (`E_CALL_001: unknown function 'err'`); coded `G8G9_timeout_build` on the final blocked
  build state (medium confidence).
- **CASE-0050** was coded `G5_capability_discovery`: the required checksum capability was
  attempted via `add_extern fs.sha256`, failed, and `E_AEP_UNKNOWN_TOOL` dominates.
- **CASE-0088** was coded `G3_constructability`: the final `replace_expression(position=type)`
  failed with `E_AEP_OP` and the required return-contract change was never constructed.
- `E_STORAGE_002`/`E_STORAGE_003`/`E_FLAG_BACKUP_SEMANTICS` appear at near-constant baselines
  across many packets and were treated as environment/storage noise, not as the residual
  mechanism.
- Where a packet supports a top-level class but not a subclass, the rubric-sanctioned
  `G6G7` label was used rather than forcing a subclass or guessing.

## Packet-level label counts (136 packets)

| Label | Count |
|---|---|
| PASS | 58 |
| G9_timeout | 22 |
| G6d_validation_boundary | 14 |
| G6c_dispatch_integration | 13 |
| G6G7 | 6 |
| G7_completeness | 6 |
| G8G9_timeout_build | 6 |
| G6b_consumer_wiring | 5 |
| G6a_local_semantic | 4 |
| G3_constructability | 1 |
| G5_capability_discovery | 1 |
| UNKNOWN / INSUFFICIENT_EVIDENCE | 0 |

## Unclassified cases

No packet required `UNKNOWN`/`INSUFFICIENT_EVIDENCE`: every packet supported at least one
top-level rubric class from the mechanical fields (`verifier_outcome`, `build_ok`,
`timeout`) plus final-evidence inspection. Subclass-level ambiguity was resolved with
`G6G7` per the rubric rather than treated as evidence insufficiency.

## Freeze status

Labels were fixed before any unblinding step (none was performed). Outputs:
`BLIND-CODING.json`, `BLIND-CODING.csv`, and this file are sealed by
`CODING-FREEZE.json` (SHA-256).
