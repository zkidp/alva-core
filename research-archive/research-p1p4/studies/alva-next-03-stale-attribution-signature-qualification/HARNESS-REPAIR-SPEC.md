# Prospective revision-envelope repair

Before host dispatch, revision-bound common tools require a canonical 64-byte
lowercase hexadecimal revision. A malformed value returns the ordinary
structured error `INVALID_REVISION_FORMAT` and does not stop an action tail.
A canonical revision that differs from authoritative current state is still
rejected as `STALE_REVISION` and preserves the existing conflict tail-stop.

The change is Research-side runner plumbing only. It does not change task,
operator, source, check, mutation, budget, or historical evidence semantics.

