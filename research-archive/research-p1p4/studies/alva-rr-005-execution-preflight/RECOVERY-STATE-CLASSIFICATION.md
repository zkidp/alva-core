# Recovery-State Classification

Classification is the Cartesian product of authoritative state change and the request-derived witness, with legality and infrastructure evaluated first.

1. Invalid operation, unsupported witness, or illegal current-state application → `RECOVERY_REJECTED`.
2. Revision/hash or host failure → `INFRA_ERROR`.
3. Witness true and state changed → `RECOVERY_APPLIED`.
4. Witness true and state unchanged → `RECOVERY_ALREADY_SATISFIED`.
5. Witness false, regardless of state change → `RECOVERY_UNRESOLVED`.

`RECOVERY_UNRESOLVED` means the recovery procedure reached a normal completion boundary but its explicit authorized operation predicate remains false. It is not repair advice. Public reason codes only name which request-derived predicate evaluated false.

The state-change bit compares canonical program state, not receipt, timestamp, log, or revision metadata. Stable entity identity is required, so an unrelated entity with the requested destination name cannot satisfy a rename witness.
