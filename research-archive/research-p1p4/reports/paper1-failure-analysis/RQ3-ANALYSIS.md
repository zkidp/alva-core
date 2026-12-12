# RQ3 Failure-Trajectory Analysis

Status: `EXPLORATORY / POST-HOC`

## Census and concentration

The coding covers all `216` formal task/interleaving A/G pairs and all `864` writer sessions. There are `43` negative A-minus-G pairs: S06 `24`, S07 `15`, S01 `2`, S02 `1`, and S03 `1`. S08 contributes no negative contrast because both arms are at the floor; it is retained only as context.

All 43 negative pairs contain the same A-arm sequence:

`STALE_REJECTION → RECOVERY_ATTEMPT → RECOVERY_OPERATION_SUCCESS → FINAL_INCORRECT`

In each, the recovery operation's before/after authoritative-state hashes are identical. The paired G group is final-correct in every case: 36 proceed directly to `FINAL_CORRECT`; seven record `DETECTED_TRUE_CONFLICT → RECOVERY_SUCCESS → FINAL_CORRECT`.

## Why 214 operation successes are not 214 correct groups

The complete A population records `214` operation-level recovery successes, but only `139` final-correct groups. Of the `75` final-incorrect groups, `67` recovery attempts made no authoritative-state change and `8` did. All `139` final-correct groups changed authoritative state during recovery; none of the no-state-change recoveries was final-correct.

Thus, “recovery success” in the runtime trace denotes successful completion of the recovery operation, not restoration of both writer intentions. This distinction is directly observed and should replace any prose that treats the two as synonymous.

## Lost-intention distribution in negative pairs

Across the 43 negative pairs, exactly one intention is absent in the final A state:

| Stratum | A/I1 absent | B/I2 absent | Both absent | Total |
|---|---:|---:|---:|---:|
| S01 | 0 | 2 | 0 | 2 |
| S02 | 0 | 1 | 0 | 1 |
| S03 | 1 | 0 | 0 | 1 |
| S06 | 9 | 15 | 0 | 24 |
| S07 | 6 | 9 | 0 | 15 |
| **Total** | **16** | **27** | **0** | **43** |

The B/I2 intention is more often absent overall (`27/43`) and within both S06 (`15/24`) and S07 (`9/15`). This is a descriptive imbalance, not evidence that the second writer is intrinsically disadvantaged.

## Repeated path and paired sequence

S06 contributes `24` `RENAME_REFERENCE_DIVERGENCE` cases and S07 contributes `15` `SIGNATURE_CALLSITE_DIVERGENCE` cases. The repeated A path is:

1. one writer publishes an authoritative change;
2. the other writer's old-base action is rejected;
3. the recovery operation reports success;
4. recovery produces no authoritative-state change;
5. the final program remains compiler-valid, but one intention predicate and the joint structural/behavioral verification fail.

The matched G sequence differs observationally: it either integrates directly (`36/43`) or detects a true conflict and performs a state-changing recovery (`7/43`); both intentions then pass. These paired sequences establish a discriminating association. They do not prove that any single recovery implementation detail caused the outcome.

## Bounded interpretation

`HIGH-CONFIDENCE OBSERVATION`: operation-level recovery success did not imply joint-intention restoration; this mismatch occurs in all 43 negative A/G pairs and more broadly in 75 A groups.

`DESCRIPTIVE PATTERN`: the dominant concentrated path is a successful recovery response with no authoritative-state change, followed by exactly one absent intention.

`PLAUSIBLE HYPOTHESIS`: the recovery protocol closed the stale-operation lifecycle without reapplying the displaced task obligation to the current state.

`UNSUPPORTED EXPLANATION`: that the model forgot, was confused, or would have succeeded with more time. The frozen trace does not establish mental state or a counterfactual.
