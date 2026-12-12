# Frozen evaluation protocol

## Grain and denominators

An obligation evidence check is one active, non-retired obligation evaluated
against the source state produced by one transition. The overall denominator is
the sum of these checks over the two uninterrupted P0-to-P8 chains.

Each check is exactly one of `REUSABLE`, `STALE_REVERIFY`, or `UNKNOWN` before
new evidence is recorded. Verifier executions are required for stale and
unknown evidence. Mapping has a separate denominator: inherited active
obligations whose prior source identity must be carried into the new state.

`FALSE_REUSE` means evidence was labelled reusable although its declared source
dependency fingerprint changed. `CONSERVATIVE_REVERIFY` is a shadow-only label:
S1 correctly invalidated a changed source dependency, but the post-seal bounded
semantic projection and AIR presence audit found the obligation fact unchanged.
The two labels never overlap.

## Prospective source policy

Bindings are qualified conventional source names, signatures, file paths,
exports and caller/callee relations. Dependency sets are fixed by obligation
role: public shape, bounded behavior, preservation, or dependency/caller. The
two public rename records authorize `response_label -> status_label` and
`format_stage -> render_stage`; BUILD-O02-1 follows the new current behavior
identity at BUILD-E03, while the separately stated compatibility obligation
remains bound to `format_stage` until retirement. Explicit absence obligations
are represented as negative source assertions.

No AIR handle, AIR revision, RecoveryContext, hidden reference plan, future
step, or transaction authority is available to operative logic.

## Decision rule

- A: complete representation, zero false reuse, complete mapping, and zero
  shadow-confirmed conservative reverify.
- B: the same correctness properties hold, but at least one conservative
  reverify or mapping precision loss is observed.
- C: false reuse, unresolved required mapping, boundary failure, or another
  reproducible authority gap occurs without an implementation defect.
- D: a concrete implementation defect prevents the evaluation.

This bounded rule is frozen before result generation. A or B authorizes P2-03
design only; it never authorizes model execution.
