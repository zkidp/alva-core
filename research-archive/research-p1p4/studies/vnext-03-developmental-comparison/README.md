# VNext-03 developmental comparison

This is a developmental/regression comparison on the previously used SS3
S06/S07 formal tasks. It is not independent confirmatory evidence.

The frozen comparison is OLD `d95b0b97b8817517a8eb60cdab945aa0ff070f4e`
versus NEW `e16cd38dc57723817df9637994d4bb566be1b310`. Both arms use the
same public writer assignments, Luna contract, budgets, per-file text-patch
surface, interleavings, and host-side final evaluator. NEW alone can inspect
and begin the bounded RecoveryContext produced by the actual NEW runtime after
a stale commit. Obligations and original targets are mechanically copied from
the public writer assignment before any mutation.

Hidden I1/I2 material is never included in a visible package, provider request,
RecoveryContext registration, or recovery prompt. It is read only by the
host-side final verifier after an integrated state has been sealed.

Run `python build_freeze.py --check` before any provider request. Raw provider
responses, full histories, workspaces, and event logs live under the ignored
`private-run/` directory. Only aggregate, identity-safe results may be added
after execution.

