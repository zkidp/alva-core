# W02-3: non-writing build preview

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
