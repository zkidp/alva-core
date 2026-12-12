# Formal Held-Out Isolation Protocol

## Stage ordering

Formal tasks cannot exist until all of the following are frozen:

1. calibration raw evidence and exclusions;
2. template-level bottleneck classifications;
3. final admission/headroom thresholds;
4. meaningful-effect boundary and exact primary test;
5. formal task count and balanced stratum allocation;
6. held-out generation/selection function and public randomness; and
7. exact arm, harness, environment, model, budget, and analysis bytes.

Calibration and formal generation use disjoint domains and entropy labels. A
mechanical audit must establish zero identity/hash overlap before formal
admission.

## Frozen task package

Every formal task is immutable and binds:

- candidate/task ID, inherited stratum, template ID, and generator position;
- public task statement;
- initial source tree;
- public compiler/check surface;
- public executable behavioral verifier;
- hidden acceptance;
- canonical reference;
- partial mutants used only for pre-execution verifier qualification;
- regression suite; and
- raw hashes and an aggregate package hash.

Reference, mutants, hidden acceptance, and hidden regression structure are not
present in the agent or support-generator environment. The public verifier and
its public contract are identical across arms.

## Admission and no replacement

Formal tasks are generated/selected once under the frozen function and retained
in deterministic order. Qualification may reject an artifact only under a
pre-frozen mechanical rule. If a stratum cannot fill its quota, the study holds;
no seed, task, template, or threshold is replaced.

After execution begins:

- no task is removed, replaced, repaired, or reclassified;
- no support payload or verifier is changed;
- every admitted scheduled outcome remains in its task-level denominator;
- ordinary timeout, budget exhaustion, no mutation, and no support eligibility
  are scientific outcomes under the frozen rule; and
- infrastructure-invalid sessions follow the pre-frozen retry/exclusion policy
  without outcome inspection or silent overwrite.

Formal tasks inherit `C` or `B` solely from their calibration-qualified template.
Formal trajectory events are mechanism measurements, never inputs to stratum
classification or task retention.

## Schedule and blindness

Each formal task receives all three arms in a frozen counterbalanced order.
Provider session identities, request seeds where supported, and task-arm slots
are fixed before calls. Runs use independent contexts and workspaces and cannot
read another arm's trajectory or output.

Analysts may validate completeness and hashes during execution but may not
compute arm outcomes until the schedule closes. The formal analysis executes
once against the frozen task-level dataset.

## Current state

`FORMAL_TASK_GENERATION = NOT_AUTHORIZED` and
`FORMAL_EXECUTION = NOT_AUTHORIZED`.
