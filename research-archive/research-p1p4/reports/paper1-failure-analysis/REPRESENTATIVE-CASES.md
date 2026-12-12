# Representative Cases

Status: illustrative, post-hoc, anonymous, and bound to frozen evidence. Selection follows the rule frozen in `CHARTER.md`; cases are not selected for dramatic appearance.

## RQ2 case 1 — recurring transitive threading

- Frozen key: `SS2-V2R1-S02-C000`, replicate `1`, R session `LUNA-V2-FORMAL-34ECF3B2743E2B7446CB624A`.
- Pattern: `OTHER_OBSERVABLE_PATTERN / TRANSITIVE_PARAMETER_THREADING`.
- Sequence: the R trajectory edits `src/app.alva` and then `src/logic.alva`, extending the new parameter through the upstream dependent path. The final compiler and structural predicates pass; behavior fails. The matched S trajectory edits the direct caller and passes.
- Why representative: lexicographically first complete case for the pattern present in all 49 selected R failures.
- Paper-safe description: “In an illustrative S02 case, R propagated the new parameter through an additional upstream function and produced a compiler-valid but behaviorally wrong program, while paired S repaired the direct caller.”

## RQ2 case 2 — isolated edit reversal

- Frozen key: `SS2-V2R1-S07-C010`, replicate `2`, R session `LUNA-V2-FORMAL-B51B5652FC015447D1CA9E11`.
- Pattern: `REPEATED_EDIT_REVERSAL` plus transitive threading.
- Sequence: five accepted edits span `logic`, three successive `app` edits, and a final `logic` edit; one later replacement restores an earlier span. The final state compiles but fails behavior.
- Why included: it is the only complete case for the second coded RQ2 pattern. It must be described as exceptional (`1/49`), not representative of the dominant concentration.

## RQ3 case 1 — rename/reference divergence

- Frozen key: `SS3-V2R1-S06-C000`, interleaving `CONCURRENT`.
- A evidence: integration-state SHA-256 `59a66dee95071b08e7c3a29cee3ff1523209439c0b7d00af461629e173fed449`; writer sessions `LUNA-V2-FORMAL-3D1D843A3166724806AB6C48` and `LUNA-V2-FORMAL-D983270249CD08D39D74870D`.
- Sequence: stale write rejected; recovery reports success but does not change authoritative state; final I1 passes, I2 fails, and joint structural/behavioral verification fails.
- Paired G evidence: SHA-256 `47becb5013017df0116589dda123d57d49f06f03ea37f70dffa7172e0b143090`; both intentions and the joint verifier pass.
- Why representative: lexicographically first complete negative S06 pair, the largest family-specific code (`24` cases).

## RQ3 case 2 — signature/call-site divergence

- Frozen key: `SS3-V2R1-S07-C000`, interleaving `CONCURRENT`.
- A evidence: integration-state SHA-256 `c397e829a129fd1ff56ed349af729eb60cccbac897e54e665d8f47fa3dcc8f19`; writer sessions `LUNA-V2-FORMAL-608003D60A5DD180D33342FD` and `LUNA-V2-FORMAL-790381B95084B538DF2A6688`.
- Sequence: stale rejection is followed by a successful recovery response with no state change; final I1 passes, I2 fails, and joint structural/behavioral verification fails.
- Paired G evidence: SHA-256 `c75baed49b2fe75f1044b881633acdaf3afb455a23ebb3493b0f67ae940231be`; G detects a true conflict, completes a state-changing recovery, and passes both intentions.
- Why representative: lexicographically first complete negative S07 pair (`15` cases).
