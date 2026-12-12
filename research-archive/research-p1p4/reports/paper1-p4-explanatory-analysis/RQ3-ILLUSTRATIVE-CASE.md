# Fixed RQ3 case: no-op recovery and an absent intention

POST-HOC illustration: SS3-V2R1-S06-C000, CONCURRENT. Both arms and both writers are bound in FIXED-CASE-EVIDENCE.json. No source snippet is a fabricated repair.

Public writer 1: rename `demo.logic.old_name` to `demo.logic.new_name` and update references. Public writer 2: change the function's output at input 0 from 3 to 8. Initially the body is `(+ (ref x) (int 3))`. Writer 1 uses a compatibility transition before removing the old name; writer 2 independently changes 3 to 8. A rejects the stale `src/logic.alva` integration.

Recovery attempt 1 is assigned to writer 2, session LUNA-V2-FORMAL-3D1D843A3166724806AB6C48. The recorded `apply_text_patch` output is:

```json
{"applied":true,"check":{"returncode":0,"status":"PASS","stderr":"","stdout":""}}
```

Before and after SHA are both `9b9c3e3301c081b05f9274dc9ca4a7821135d35915ede85eda4bc2cf13f14642`. Event order is STALE_WRITE_REJECTED → RECOVERY_SUCCESS → FINAL_INCORRECT. The actual A final source contains `new_name` with body `(+ (ref x) (int 3))`; the actual paired G source contains `new_name` with body `(+ (ref x) (int 8))`. A has COMPILER/I1 true, I2/STRUCTURAL/BEHAVIORAL false; G passes all five.

## What SUCCESS promised

The frozen `SessionRuntime.execute` treats applying complete file content plus a passing project check as `applied=true`, including an identical-content write. `recover_group` emits RECOVERY_SUCCESS when its post-attempt common project check passes. It does not consult both intention predicates at that point; final verification is separate. Recovery has at most two actors, with one response per attempted actor, and can return after the first check-valid attempt. This operational contract explains why local success and final failure can coexist. It is not evidence that a tool falsely promised joint-intent correctness.

Across all 214 `RECOVERY_SUCCESS` groups, the single recovery response contains 188 accepted patches, 18 rejected patches, and eight inspection-only actions. In the 43 negative A-minus-G pairs, none changes authoritative state: 24 are accepted same-content writes, 14 are rejected patches, and five are inspection-only. The paired Git arm cleanly line-merges 120 of the 214 same-file stale cases. The only eight state-changing A recovery failures are all in S08, where both arms are at the floor. These facts make the result a property of the tested whole-file rejection and one-response recovery protocol, not a general comparison of authoritative stores with Git.

The initial and final sources, actual local output, before/after hashes, contract hash, event sequence and paired G are directly archived. Recovery arguments are stored only as a digest in the selected integration record; we do not pretend that digest is recovered literal content. No hidden evaluator was used as a recovery hint. General claims about recovery ease, intent causality, or an untried extra turn are unsupported.
