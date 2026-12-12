# SS2 Preregistration Draft

Status: `DESIGN_ONLY_DRAFT`  
Model execution: `NOT_AUTHORIZED`

SS2 uses a three-arm, task-paired design: PLAIN, STRUCTURED-EQUIVALENT, and
REPAIR-CLOSURE. All arms use the same ALVA build, compiler, diagnostics,
transaction lifecycle, transactional-text mutation tool, model, prompts,
tasks, verifier, budgets, and termination rules. P and S receive identical
diagnostic atoms with different serialization. R receives S plus the frozen
observational closure defined in `SS2-REPAIR-CLOSURE-SPEC.md`.

The formal population is 96 fresh tasks, 12 per coordination stratum. Each
task has three independent sessions per arm. The primary inferential unit is
task and the primary contrast is task-paired R minus S correctness. The null is
`Delta_R <= 0.05`; a one-sided paired t test at alpha 0.05 must place the 95%
lower bound above 0.05. P versus S is a secondary representation/equivalence
assessment, not a second success-bearing primary.

Sixteen pilot-only tasks receive two replicates per arm under masked arm IDs.
They calibrate floors, ceilings, variance, caps, and accounting and never enter
formal inference. Exact pilot, formal, reserve, and retire membership and order
freeze after qualification and before the first pilot call. Pilot data can only
continue the entire frozen design or stop it; it cannot choose formal tasks.
Any design amendment after pilot data requires a fresh task population; no
pilot outcome may tune the guidance payload.

Before calibration, every closure must pass the separate Mechanical Impact
Oracle gate in `SS2-TREATMENT-FIDELITY-ADMISSION.md`. The closure generator may
read only contemporaneous compiler/program/diagnostic state and cannot read
either oracle, reference, verifier, hidden task structure, outcome, or seed.

After task and guidance artifacts freeze, a committed seed creates a blocked
schedule balanced by stratum, task, arm, replicate, and block. Analysts remain
arm-masked until primary artifacts hash-freeze. No outcome-based exclusion or
replacement is allowed.

Decision labels are `PASS`, `MIXED`, `FAIL`, and `SAFETY_FAILURE`. PASS requires
the primary information-effect test and no safety failure. Representation,
mechanism, tokens, and latency are reported regardless but cannot create PASS.
