# t07 case study: semantic intent vs. protocol operation granularity
Post-hoc analysis of frozen A/C trajectories only (no model calls, no new runs). Experiment 1 = AEP 0.6 (`alva-v0.6.1-paper-artifact`), Experiment 2 = AEP 0.7 (`alva-v0.7-replication-artifact`). Same host, model (deepseek-v4-flash), task set, prompts and verifier; only the protocol and the gateway entrypoint changed.
**Raw trajectories.** The session transcripts are archived outside the repository and listed with SHA-256 in `raw-manifest.json` (455 files, ~5.4 MB). All numbers in this report can be regenerated from `trajectory_stats.json` alone via `case_study_t07.py`; point `ALVA_CASE_RAW` at the archive to re-derive the per-call classification from scratch.
## Question

AEP 0.7 eliminated the gateway/harness defect and lowered pooled mode-C cost, but t07 (signature migration) got *worse*. Is the residual cost harness, protocol friction, or the mismatch between semantic intent and available operation granularity?
## 1. t04 vs t07: matched-intent vs. unmatched-intent
| metric | t04 C (Exp1) | t04 C (Exp2) | t07 C (Exp1) | t07 C (Exp2) | t07 A (Exp1→Exp2, control) |
|---|---:|---:|---:|---:|---:|
| semantic intent | rename entity + migrate callers | rename entity + migrate callers | signature migration (3 intents) | signature migration (3 intents) | same t07 task, text edit |
| final verifier pass | 5/5 | 3/3 | 5/5 | 3/3 | 4/5 → 3/3 |
| minimal semantic ops | 1 | 1 | 3 | 3 | 3 |
| shell commands (med) | 70 | 93 | 140 | 204 | 27 → 29 |
| AEP ops (med) | 38 | 55 | 151 | 188 | — |
| inspections (med) | 23 | 35 | 48 | 76 | — |
| mutation ops (med) | 7 | 16 | 39 | 51 | — |
| construction ops (med) | 0 | 0 | 7 | 41 | — |
| protocol errors (med) | 17 | 15 | 25 | 29 | 0 |
| check_transaction failures (med) | 0 | 0 | 2 | 1 | — |
| first check passes | 5/5 | 3/3 | 0/5 | 1/3 | 4/5 → 1/3 |
| aborts (med) | 2 | 0 | 8 | 6 | — |
| input tokens (med, M) | 2.01 | 1.75 | 9.69 | 20.52 | 0.40 → 0.48 |
| wall-clock (med, s) | 315 | 279 | 833 | 1053 | 98 → 167 |
| TAF (AEP ops / semantic ops) | 38 | 55 | 50 | 63 | ≈1 edit per intent (A) |
Definition notes: *inspections* = inspect_* + list_candidates; *mutation ops* = add_param/add_call_arg/change_field/replace_expression/append_step/rename_entity/rename_symbol/delete_entity/set_effect/add_cap/add_field/add_record_field; *construction ops* = create_* + add_function. TAF = AEP ops ÷ minimal semantic ops (t07: 3, t04: 1).
**Normalized cost metrics** (medians; positional errors counted from failure shapes containing `unsupported position`; rate = errors ÷ AEP ops × 100):
| metric (median) | t04 C Exp1 | t04 C Exp2 | t07 C Exp1 | t07 C Exp2 |
|---|---:|---:|---:|---:|
| tool calls / run (AEP ops) | 38 | 55 | 151 | 188 |
| shell commands / run | 70 | 93 | 140 | 204 |
| construction ops / run | 0 | 0 | 7 | 41 |
| repeated inspections / run | 1 | 5 | 5 | 33 |
| validation failures / run | 0 | 0 | 2 | 1 |
| positional errors / run | 0 | 0 | 2 | 16 |
| positional errors / 100 AEP calls | 0.0 | 0.0 | 1.3 | 7.5 |
**Reading.** t04's intent has a matching high-level op (`rename_entity` with system propagation): each semantic op costs ≈22–69 AEP ops, first check passes 8/8, zero check failures, and Exp2 reduces wall/tokens. t07's intent (insert a parameter, splice a JSON segment into a nested expression, migrate call sites) has no matching op: each semantic op costs ≈26–102 AEP ops (median TAF 50→63), first check fails 7/8, aborts and repair churn dominate, and Exp2 makes it *more* expensive (tokens 9.7M→20.5M, wall 833s→1053s).
## 2. Tool-call taxonomy: what AEP 0.7 eliminated vs. what persists
Per-call categories (medians over t07/C runs). Categories are assigned by the deterministic rules in `case_study_t07.py`; raw per-tool counts are in `trajectory_stats.json`.
| category | t07 C Exp1 (0.6) | t07 C Exp2 (0.7) | verdict |
|---|---:|---:|---|
| harness (gateway bootstrap/port/ps) | 7 | 2 | nearly eliminated (0 in 2/3 Exp2 runs) |
| tool-surface probing (strings/binary grep) | 8 | 14 | persists |
| repeated inspection (same target re-read) | 5 | 33 | persists, worse |
| revision lookup (re-resolve hex/entity) | 0 | 25 | 0→present: hash addressing became practical in 0.7 |
| stale-revision errors | 0 | 0 | 0 in both; 0.7 auto-maps by design |
| protocol errors (unknown tool/bad JSON/no txn/schema) | 25 | 29 | 43→52 message shapes; Exp2 collapses to 7 stable error codes |
| check_transaction failures (semantic) | 1 | 1 | persists |
| reconstruction (rename workaround + post-failure rebuild) | 11 | 31 | persists, worse |
| abort_transaction | 7 | 5 | 7→5, persists |
| unpaired/truncated responses (output-cap artifact) | 51 | 1 | nearly eliminated (51→1) |
**Failure-shape distribution** (all ok:false AEP responses, t07/C):
| error shape | Exp1 (0.6) | Exp2 (0.7) |
|---|---:|---:|
| `0.6|entity not found` | 39 | 0 |
| `0.6|entity has no name` | 9 | 0 |
| `0.6|no transaction` | 9 | 0 |
| `E_AEP_OP|entity not found` | 0 | 8 |
| `0.6|empty gateway response` | 8 | 0 |
| `0.6|check failed: error: E_MODULE_004` | 6 | 0 |
| `E_AEP_004|E_AEP_004: node kind 'module'` | 0 | 6 |
| `E_AEP_OP|check failed: 0:0: error` | 0 | 6 |
| `E_AEP_OP|unsupported position '0' for` | 0 | 5 |
| `0.6|test not found` | 5 | 0 |
| `0.6|E_AEP_002: node kind 'function'` | 5 | 0 |
| `E_AEP_NO_TRANSACTION|E_AEP_NO_TRANSACTION` | 0 | 5 |
| `E_AIR_DANGLING_CHILD|E_AIR_DANGLING_CHILD: create_node child` | 0 | 4 |
| `0.6|check failed: 0:0: error` | 4 | 0 |
| `E_AEP_OP|unsupported position …` (positional edit friction) | 13 | 49 |
**Verdict.** What 0.7 eliminated is *harness and protocol-surface* friction: gateway bootstrap, empty-gateway responses, unknown-tool probing, unpaired responses. What persists and dominates t07 is *expression-level surgery*: `replace_expression` position errors (`unsupported position 'arg:0'/'args/0'/'arg:1'/'0'`), repeated inspections to recover revisions, `rename_entity`/`change_field` workarounds for signature migration, and check-failure→repair cycles. No stale-revision errors appear in either protocol: in 0.6 stale writes silently hit ghost nodes (a documented bug), in 0.7 the protocol auto-maps them to latest head.
Honesty note: `unpaired` = an AEP call in a multi-call shell line whose JSON response is missing from the captured output (mostly output truncation in long `inspect` results, occasionally a hard gateway failure). It is a measurement artifact, not a protocol category; Exp1's 235 occurrences vs. Exp2's 32 partly reflect that agents in Exp2 ran one AEP call per command more often.
## 3. Trajectories: matched op (t04) vs. unmatched op (t07)
### t04 C (Exp2, run-01; 24 AEP ops) — one rename, first check ok
```text
inspect_project✗ → begin_transaction → inspect_module×3 → inspect_body×2 → inspect_function×2 → inspect_entity×5 → rename_entity✗×2 → change_field → rename_entity✗ → rename_entity → inspect_module → inspect_body → inspect_function → check_transaction → commit_transaction
```
### t07 C (Exp2, run-00; 136 AEP ops) — probe → surgery → repair loop
```text
inspect_project✗ → inspect_module✗ → begin_transaction → inspect_project → inspect_module → inspect_body×3 → inspect_test✗ → inspect_test → list_tools✗ → add_param → inspect_function → rename_entity✗ → inspect_entity → inspect_entity✗ → rename_entity✗ → change_field → inspect_function → abort_transaction → begin_transaction → change_field → add_param → inspect_function → inspect_entity → inspect_entity✗ → change_field → inspect_function → inspect_entity → inspect_entity✗ → inspect_entity×2 → change_field → inspect_function → change_field → inspect_function → preview_semantic_diff → change_field → inspect_entity×3 → inspect_function → snapshot✗ → check_transaction✗ → add_param → inspect_function → check_transaction✗ → inspect_entity → begin_transaction → change_field → inspect_function → …
```
### t07 C (Exp1, run-03; 79 AEP ops) — same loop under AEP 0.6
```text
inspect_project✗ → inspect_module✗ → inspect_project✗×2 → begin_transaction → inspect_project✗ → inspect_module✗ → inspect_function → inspect_function✗×2 → inspect_test✗×2 → inspect_test → add_param → inspect_function → inspect_entity✗×3 → add_param → inspect_entity✗ → rename_entity✗×2 → create_literal✗ → inspect_entity✗×2 → delete_entity✗×3 → add_function → inspect_function → add_function → inspect_function → inspect_function✗ → inspect_entity✗ → rename_entity✗ → inspect_entity✗×4 → change_field✗×2 → inspect_entity✗×2 → rename_entity✗×3 → inspect_entity✗×2 → rename_entity✗×2 → rename_symbol✗×2 → rename_entity✗×2 → add_function → change_field → inspect_entity✗ → check_transaction✗ → abort_transaction → inspect_project✗ → begin_transaction → inspect_function✗ → check_transaction → change_field → inspect_function → inspect_module✗ → …
```
The t07 pattern is identical across both protocols: `inspect → add_param → rename/change_field workaround → create_literal/reference/call → replace_expression → check ✗ → inspect → replace_expression → check ✓ → commit`, with aborts and transaction restarts interleaved. t04 compresses to `inspect → rename_entity → check ✓ → commit`.
## 4. Per-run t07/C detail (validation cycles, aborts, commits)
| exp | run | AEP ops | check_txn | check fail | first ok | aborts | commits | commit fail | wall s |
|---|---|---:|---:|---:|---|---:|---:|---:|---:|
| Exp1 | 0 | 195 | 3 | 2 | ✗ | 14 | 1 | 0 | 1289 |
| Exp1 | 1 | 207 | 2 | 1 | ✗ | 8 | 1 | 0 | 1186 |
| Exp1 | 2 | 151 | 3 | 2 | ✗ | 8 | 1 | 1 | 833 |
| Exp1 | 3 | 94 | 6 | 4 | ✗ | 5 | 1 | 0 | 474 |
| Exp1 | 4 | 79 | 3 | 1 | ✗ | 3 | 1 | 0 | 618 |
| Exp2 | 0 | 136 | 8 | 6 | ✗ | 4 | 1 | 0 | 916 |
| Exp2 | 1 | 188 | 2 | 0 | ✓ | 6 | 2 | 0 | 1351 |
| Exp2 | 2 | 305 | 2 | 1 | ✗ | 6 | 1 | 0 | 1053 |
## 5. Interpretation (paper-ready)
t04 demonstrates the benefit of semantic operations when protocol granularity matches programmer intent; t07 demonstrates the cost when an agent must synthesize a high-level refactoring from low-level expression surgery. The t07 residual cost is not harness: AEP 0.7 eliminated gateway bootstrap, empty-gateway responses, and unknown-tool probing, yet t07 got *more* expensive because the dominant category is inspection→reconstruct→replace→repair churn. The trajectory evidence indicates that operation granularity is the dominant remaining source of interaction cost in t07: one signature-migration intent costs a median of ~50–63 AEP operations, dominated by `replace_expression` positional surgery, revision re-resolution, and validation-repair loops.
TAF is presented as a *descriptive tool-amplification measure* for this case study, not as a formal universal benchmark metric: the semantic-intent count involves manual task encoding, so the raw per-run indicators above (tool calls, construction ops, repeated inspections, validation failures, positional-error rate) are the primary evidence and TAF is an aid to interpretation.

**Design hypothesis (not yet implemented, deliberately not overfit).** Larger-granularity structure operations—signature migration, subtree transformation, bulk call-site migration, and position-free expression splicing—should be evaluated on *held-out restructuring tasks*, not re-run on t07, to avoid benchmark overfitting.

