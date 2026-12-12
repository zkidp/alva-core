# SS1 Design Decision

## A. READY FOR TASK AUTHORING / CALIBRATION

SS1 is justified as a new study and is ready for treatment-blind task authoring
and calibration, subject to reviewer acceptance of this package.

The causal contrast is sufficiently isolated: both arms use the same binary,
backend, mutation operation set, semantic atoms, model, tasks, and verifier.
Only schema/response economy and interaction composition differ. The primary
token endpoint uses provider/API accounting rather than wire bytes, and the
paired estimand is unambiguous.

Power simulation identifies a feasible but material budget: 120 tasks × two
arms × three replicates = 720 formal sessions. At the selected 0.70 baseline,
0.075 margin, and true preservation, simulated correctness power is 0.8416.
Ten percent is the token SESOI and PASS boundary; power is 0.9996 at the 20%
design alternative. Joint power is at least 0.8270 across the three modeled
cross-endpoint task loadings. At a 15% actual reduction, joint power is only
about 0.66 and is an explicit sensitivity. The selected margin is frozen for
task authoring and cannot be relaxed after calibration.

This decision does **not** authorize model execution, a formal schedule, or
Substrate V1 changes. If blinded calibration shows variance, floor/ceiling,
accounting, arm-equivalence, or task-supply failure outside the frozen design
envelope, the correct terminal is `DESIGN REQUIRES REVISION`, not an adaptive
repair.

Next gate: independent reviewer checks arm isolation, semantic-atom equality,
API-token accounting, the 0.075 margin, simulation size/type-I behavior, and
the 820-call absolute ceiling. Stop after that review; do not begin SS2 in
this design execution.
