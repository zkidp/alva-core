# Recovery Outcome Contract

The API returns an enum plus machine-readable witness and revision fields. A single `success: true` is forbidden.

| Outcome | Required meaning |
|---|---|
| `RECOVERY_APPLIED` | Authoritative state changed and the explicit operation-request witness holds in the resulting state. |
| `RECOVERY_ALREADY_SATISFIED` | State did not change because the current authoritative state already satisfies the witness. |
| `RECOVERY_UNRESOLVED` | The recovery procedure completed without infrastructure failure, but the witness does not hold; state may or may not have changed. |
| `RECOVERY_REJECTED` | The operation is malformed, unsupported for intent checking, or cannot legally be replayed under the current revision/operation contract. |
| `INFRA_ERROR` | Runtime, adapter, or evidence-integrity failure prevents interpretation. |

Each result binds `base_revision`, `current_revision`, `resulting_revision`, `state_changed`, `witness_status`, and a bounded reason. Revision/hash mismatch is `INFRA_ERROR`, not a model or program failure. Unsupported intent is `RECOVERY_REJECTED` with `INTENT_NOT_MACHINE_CHECKABLE`; the implementation never guesses a witness.

The contract says only whether the explicit operation-level promise was restored. It does not claim task completion, joint-writer correctness, behavioral correctness, or hidden-test success.
