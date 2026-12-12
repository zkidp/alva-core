# Historical Recovery-Semantics Audit

Status: read-only reproduction of Paper 1 RQ3 post-hoc development evidence; not a new estimand.

The frozen census records `214` operation-level recovery successes, `139` final-correct groups, and `75` final-incorrect groups. Among the 75 incorrect groups, `67` recovery attempts made no authoritative-state change and `8` changed state but remained final-incorrect. Every one of the `139` final-correct groups changed authoritative state during recovery.

The `43` negative A-minus-G pairs all exhibit:

`stale rejection → recovery attempt → recovery-operation success → no authoritative-state change → final incorrect`

Exactly one final intention predicate is absent in each selected A group (`I1`: 16; `I2`: 27; both: 0). Their paired G groups are all final-correct; 36 integrate directly and seven use a state-changing recovery.

Under the candidate contract, the repeated A outcome is `RECOVERY_UNRESOLVED`, not `RECOVERY_APPLIED`: the procedure completed, but the explicit displaced intent was not restored. The eight state-changing failures show why this distinction cannot be reduced to a changed/unchanged hash check. This classification is developmental and does not alter Paper 1 outcomes, hypotheses, or denominators.

Frozen sources:

- `reports/paper1-failure-analysis/RQ3-ANALYSIS.md`
- `reports/paper1-failure-analysis/RQ3-TRAJECTORY-CODES.json`
- `reports/paper1-failure-analysis/SUCCESS-FAILURE-CONTRASTS.md`
- `reports/paper1-failure-analysis/VALIDATION.json`
