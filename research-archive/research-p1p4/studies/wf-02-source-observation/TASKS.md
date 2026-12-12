# WF-02 public maintenance requirements — before comparison inputs

All three tasks start independently from the WF-01 build_system example at
`49baab047cc749b3650404fcebc24f2724e3278e`. Do not stack their solutions.
Original B1–B11 and WF-01 config tests remain regressions. No task was selected
using either arm's success; there have been no arm/model executions. These are
three ordinary maintenance needs, not semantic-operation-shaped puzzles.

## W02-1: reject missing dependencies before publishing builds

A manifest dependency must name another current manifest package. Reject any
missing dependency with nonzero exit and a diagnostic identifying both the
referrer and missing name. Detect this before changing existing output/state
file bytes or publishing any new output/state file, even if an earlier package
could otherwise build. Do not resurrect a removed package from old state.
Cycle rejection still applies. Valid graphs must retain WF-01 behavior.
Creating empty administrative directories is allowed; publishing artifacts is
not. Check cold and previously built roots and more than one missing name.

## W02-2: explicit targeted builds

Add `ALVA_BUILD_TARGETS`, a comma-separated set of requested package names.
Absent or empty means the existing all-packages build. Nonempty input accepts
duplicate names but rejects empty list elements or unknown names with nonzero
exit and a useful diagnostic before publishing output/state changes.
Build/report exactly requested packages plus their transitive prerequisites,
once each, in the existing deterministic topological order. Do not build or
report reverse dependents unless requested. Unrelated source files need not be
read. Persist only participating packages; later full builds must correctly
catch up on changed prerequisite outputs. Config invalidation still applies.

## W02-3: non-writing build preview

Add `ALVA_BUILD_DRY_RUN=1`. All other values keep existing execution behavior.
Preview the same full build decisions in the same order using `WOULD_BUILD`
instead of `BUILT`, and `CACHED` for hits. Compute downstream decisions as if
planned predecessors had built. Do not change any file bytes or add/remove
files/directories below the root, including tmp/state/out, on success or cycle
failure. Ignore build-promotion failpoints because no promotion occurs.
Cold roots, cached restarts, changed config/source, and legacy state must work.
The immediately following normal build on unchanged inputs must agree with the
preview after substituting BUILT for WOULD_BUILD. An intervening change requires
a fresh preview. Concurrent writers are not part of this task.

## Acceptance boundary

`acceptance.py` is a black-box process/filesystem implementation of these public
requirements, independent of application internals. It supplies no reference
solution or edit plan and is not a separately authored/held-out oracle. The
same Codex preparation session wrote it. It is visible equally to both arms.
No compiler, AIR authority, or persistence architecture rewrite is required.
