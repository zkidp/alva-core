# Frozen Observable Coding Scheme

Frozen before detailed trajectory inspection. Codes may co-occur unless explicitly stated. A code is assigned only from task text, request/tool/event order, tool arguments/results, source-state hashes, and frozen verifier outcomes. Absence of a visible event is not evidence of an unobservable mental state.

## Common phase labels

- `TASK_UNDERSTANDING`: inspection/guidance events before the first task-relevant mutation.
- `CONSTRUCTION`: first mutation through the first compiler/project-valid state.
- `PROPAGATION`: edits to required dependent sites or cross-writer state after a target edit.
- `VERIFICATION`: checks/tests/verifier observations and subsequent repairs.
- `TERMINATION`: final response or resource stop while an observable obligation remains failed.
- `UNDETERMINED_PHASE`: the frozen record cannot locate the divergence.

## RQ2 codes

- `NO_RELEVANT_GUIDANCE_USE`: R exposes repair guidance but no recorded guidance read/inspect action and no edit targets any explicitly enumerated guidance site.
- `GUIDANCE_INSPECTED_NO_ACTION`: guidance is delivered or inspected, but no later edit targets an enumerated site before termination.
- `OVER_PROPAGATION`: assign only when an independent frozen necessary-site or forbidden-site oracle marks at least one edited site outside the permissible set. Never infer it from failure alone.
- `UNNECESSARY_SITE_EDIT`: assign only when frozen unnecessary-site ground truth exists and marks the site unnecessary; otherwise record `NOT_OBSERVABLE`.
- `MISORDERED_REPAIR`: a dependency-site mutation precedes a required target-site mutation where the frozen repair dependency relation explicitly requires the opposite order.
- `TARGET_FIXED_DEPENDENCY_BROKEN`: final target predicate passes and at least one required dependency predicate fails.
- `DEPENDENCY_FIXED_TARGET_BROKEN`: all required dependency predicates pass and the target predicate fails.
- `REPEATED_EDIT_REVERSAL`: a later accepted edit restores exact earlier bytes at the same span or reverses an earlier recorded replacement.
- `VALID_INTERMEDIATE_ABANDONED`: an intermediate revision passes the complete frozen task verifier, followed by an accepted edit and a failing final revision.
- `BUDGET_EXHAUSTION`: terminal disposition explicitly records a request/tool/token/wall budget limit.
- `PREMATURE_TERMINATION`: a normal finish/stop occurs with a known failing verifier and remaining recorded request and token headroom.
- `COMPILER_FEEDBACK_LOOP`: at least two failing compiler/check results with no intervening accepted edit that changes the diagnosed site or diagnostic class.
- `OTHER_OBSERVABLE_PATTERN`: complete event sequence is recorded but no listed code fits; include a literal evidence note.
- `NO_CLEAR_TRAJECTORY_DIFFERENCE`: paired R/S event features have no coded R-only difference before their final outcomes.

Repair-closure use is reported separately as `delivered`, `inspected`, `site_acted_on`, `edit_order_changed`, and `additional_check_loop`; these are mechanical fields, not claims about attention or cognition.

## RQ3 codes

- `STALE_REJECTION`: an operation is explicitly rejected because its base/revision is stale.
- `RECOVERY_ATTEMPT`: a recovery/begin-again/re-read-and-reapply event follows stale rejection.
- `RECOVERY_OPERATION_SUCCESS`: the recovery operation itself returns success.
- `INTENT_A_LOST_AFTER_RECOVERY`: final frozen I1/A-intention predicate is false after a recovery attempt.
- `INTENT_B_LOST_AFTER_RECOVERY`: final frozen I2/B-intention predicate is false after a recovery attempt.
- `BOTH_INTENTS_NOT_RESTORED`: both final intention predicates are false.
- `RETRY_WITH_OBSOLETE_STATE`: a post-rejection action repeats a rejected base revision or identical stale arguments.
- `OVERWRITE_AFTER_RECOVERY`: frozen state/diff evidence shows a recovered publication replaced a concurrent accepted change.
- `RENAME_REFERENCE_DIVERGENCE`: final rename predicate and required reference/update predicates disagree.
- `SIGNATURE_CALLSITE_DIVERGENCE`: final signature predicate and required call-site predicates disagree.
- `LOCK_OR_COORDINATION_DELAY`: explicit lock/wait/coordination events consume an ordinal interval; duration is reported without attributing intent.
- `BUDGET_EXHAUSTION`: terminal disposition explicitly records a resource limit.
- `PREMATURE_TERMINATION`: normal finish/stop with a known failed joint verifier and remaining request/token headroom.
- `SUCCESSFUL_RECOVERY_FINAL_FAILURE`: `RECOVERY_OPERATION_SUCCESS` is present but final joint correctness is false.
- `NO_CLEAR_TRAJECTORY_DIFFERENCE`: paired A/G observable sequences expose no coded A-only difference.

Operation-level recovery success is never treated as restoration of both intentions. `I1`, `I2`, compiler, structural, and behavioral outcomes remain separate fields.

## Contrast and frequency rules

- Unit for RQ2 event coding: formal session. Unit for paired contrast: task/replicate.
- Unit for RQ3 event coding: formal integrated group/task/interleaving. Writer sessions are subordinate timeline records.
- Counts include category count, distinct task count, distinct session/group count, stratum, arm, and final success/failure.
- No significance test is performed.
- A code occurring as often in success controls as failures is not presented as explaining failure.
