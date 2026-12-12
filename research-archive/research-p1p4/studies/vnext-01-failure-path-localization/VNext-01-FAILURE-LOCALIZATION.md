# VNext-01 failure localization

## Outcome

The strongest next implementation target is intent-preserving recovery and its
event semantics. These frozen cases do **not** establish atomic multi-patch as a
prerequisite: all 18 formal S06/S07 targets have compiler-valid per-file paths
when temporary compatibility symbols are used. Atomic multi-patch remains a
candidate usability improvement, not a demonstrated reachability requirement.

This is post-V2 developmental diagnosis. It does not revise the confirmatory
analysis or turn any held metric into a pass.

## SS2: repair-closure failures are behavior failures, not compiler failures

Among 96 task-level contrasts, 22 are nonzero and all favor S over R: 12 in S02
and 10 in S07. At the session level, R has 49 failed replicates, concentrated in
S02 (33) and S07 (16). Every one of the 49:

- passes the compiler/project predicate;
- fails only the independent `BEHAVIOR` predicate;
- has a matched P replicate that passes;
- has a matched S replicate that passes; and
- has identical matched P and S final-state hashes.

For example, `SS2-V2R1-S02-C004`, replicate 1, ends in the same passing state
under P and S. R instead changes both `src/app.alva` and `src/logic.alva`,
propagates an extra parameter, passes the compiler, and fails behavior. This is
a concrete trajectory-level localization. It does not by itself identify the
cognitive cause or prove that closure content caused the extra propagation.

## SS3: mechanical recovery success is not joint-task success

Of 216 A-arm integration states, 214 enter recovery. All 214 report
`RECOVERY_SUCCESS`, and all 214 pass the compiler predicate. Only 139 pass the
joint verifier; 75 remain final-incorrect.

The 75 final-incorrect recovery states partition exactly as follows:

- 16 lose both I1 and I2;
- 28 lose I1 while retaining I2;
- 31 retain I1 while losing I2.

All 75 also fail structural and behavioral verification. Thus
`operation_succeeded`, `state_committed`, `public_checks_passed`, and
`joint_task_verifier_passed` cannot be represented by one recovery-success bit.
`SS3-V2R1-S06-C000--CONCURRENT--A` is the minimal concrete example: stale write
rejection is followed by an accepted, compiler-passing recovery patch, but I2,
structural, and behavioral verification fail.

## S06/S07 action-path witnesses

The replay covers the 9 formal rename-edit candidates (S06) and 9 formal
signature-call-site candidates (S07).

For each candidate, exactly two source files differ between P0 and Tstar. Both
orders of directly installing those final files were exhaustively replayed
through the frozen A-arm `apply_text_patch` semantics. None of the 36 orders
reached Tstar because the first final-file replacement failed the per-step
project check and was rolled back.

Compatibility bridges then reached Tstar for all 18 candidates while every
intermediate patch passed the project check:

- S06 uses three steps: temporarily export both old and new names, move the
  caller, then remove the old name.
- S07 uses five steps: add a temporary two-argument function, move the caller
  to it, install the final signature beside the temporary function, move the
  caller to the final function, then remove the temporary function.

This proves a legal per-file path exists for these frozen examples under the
disclosed replay build. It does not prove that a model can discover the path,
that every real conflict is reachable, or that batch operations would not make
these changes easier.

## Implementation decision for VNext-02

Proceed first with a minimal recovery-context projection that distinguishes
base revision, current revision, public original request, proposed and
concurrent changes, and remaining or unknown obligations. Preserve full
evidence system-side and keep hidden I1/I2 and final verifiers evaluator-only.

Add typed execution events in the common runtime layer, at minimum separating
operation acceptance, authoritative commit, public-check status, recovery
entry, and independent joint-verifier status. Do not backfill these as V2
metrics.

Do not make atomic multi-patch the first large implementation. The witness
shows that these cases are expressible today, although the safe paths require
temporary compatibility constructs. Revisit a batch operation as a separate
mechanism only if development comparisons show the existing safe paths are a
material discoverability or cost obstacle.

## Explicit unknowns and limitations

- The exact frozen binary SHA-256 is
  `d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad`.
  It was unavailable locally. The source-identical Rust 1.89 locked rebuild
  used for path replay has SHA-256
  `6642d0d97873581b5639acf0b19f0927f9abc110bf38806422a089eace791d4e`.
- Exact-byte formal compiler evidence remains authoritative for P0, T1, T2,
  their compositions, and Tstar. Intermediate compatibility states are only
  confirmed on the disclosed rebuild until the frozen binary is provisioned.
- Tstar-guided paths are evaluator-side existence witnesses, not agent-visible
  recovery demonstrations.
- SS2 trajectories localize the failure but do not establish why R selected
  the behavior-wrong solution.
- Frozen V2 telemetry cannot retrospectively supply the missing SS1
  rejected-mutation metric or SS2 unnecessary-site sentinel.

Model calls: `0`.
