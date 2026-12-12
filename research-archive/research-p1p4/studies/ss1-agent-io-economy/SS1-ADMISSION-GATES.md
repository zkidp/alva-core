# SS1 Admission Gates

Passing this design review authorizes only task authoring and blinded
calibration. Formal model execution requires all gates below to be frozen and
reviewed in order.

## G0 — design closure

- all required SS1 design artifacts exist and hash cleanly;
- mechanical design validator passes;
- reviewer accepts arm isolation, endpoints, margin, simulation, and budget;
- decision is `A. READY FOR TASK AUTHORING / CALIBRATION`.

## G1 — implementation binding

- exact `alva-core` commit and binary SHA-256 frozen;
- both profiles generated from the same operation registry and binary;
- tool schemas, prompts, harness, tokenizer/accounting adapter, and execution
  environment frozen by raw-content SHA-256;
- no Substrate V1 behavior change since design baseline without prospective
  amendment and complete requalification.

## G2 — arm isolation and zero-model rehearsal

- Arm V and C difference manifest mechanically instantiated;
- matched scripted traces show identical obtainable semantic atom multisets;
- identical mutation, diagnostic, diff, checker, verifier, and final AIR state;
- no Arm C-only semantic answer or capability;
- 100% scripted trace success across every operation family used by tasks;
- any mismatch terminates as `HOLD_SS1_ARM_INFORMATION_NON_EQUIVALENCE`.

## G3 — task-bank provenance

- 160 fresh candidates, exactly 20 per stratum;
- independent Author A, Author B, and Reviewer C identities and allowed-input
  attestations frozen before content;
- each predecessor output frozen before the next role accesses it;
- E4/E5 tasks and outcomes excluded from the candidate and formal population;
- no model-authored gold, reference, obligation, or verifier.

## G4 — qualification and calibration

- reference and wrong-variant verifier tests pass deterministically;
- both arms can express all required actions under the common mutation policy;
- arm-masked pilot uses 16 pilot-only tasks, two per stratum, two replicates per
  arm: 64 sessions excluded from confirmation;
- pooled pilot success confidence interval does not indicate floor below 0.20
  or ceiling above 0.95 under the frozen interval rule;
- observed task-level variance and arm pairing fall within the simulation
  envelope; otherwise `DESIGN REQUIRES REVISION`;
- provider accounting supplies every co-primary token field without inference.

## G5 — formal population and schedule freeze

- exactly 120 qualified formal tasks, 15 per stratum;
- exactly 24 ordered reserves, three per stratum;
- task IDs, bytes, references, verifiers, hashes, and arm-neutral statements
  frozen before schedule seed reveal;
- schedule contains exactly 720 sessions and balances arm/replicate/order;
- model, model snapshot, reasoning setting, caps, prompt, environment, and
  retry/incident policy frozen;
- analysts receive masked arm IDs until primary results are locked.

## G6 — telemetry and evidence rehearsal

- provider usage reconciliation passes on non-formal smoke calls authorized
  specifically for telemetry validation;
- session records satisfy `SS1-TELEMETRY-SCHEMA.md`;
- no missing/negative/inconsistent usage fields;
- evidence directories are append-only and schedule-bound;
- crash/resume and duplicate-session handling fail closed;
- zero-model harness rehearsal covers all 720 schedule positions without
  sending an API request.

## G7 — execution authorization

A separate protocol-owner record must bind exact hashes for protocol, task
bank, schedule, binary, schemas, prompts, verifier manifest, analysis plan,
environment, model, and budget. It must explicitly say
`SS1_FORMAL_EXECUTION_AUTHORIZED`. No preceding artifact implies authorization.
The same record must bind an absolute program model-call ceiling of 820:
12 telemetry smoke, 64 blinded pilot, 720 formal, and at most 24 incident
reserve calls. Each incident call requires a frozen outcome-blind incident ID;
unused capacity cannot be reassigned.

## Stop rules

Stop without repair after outcome access for arm impurity, semantic mismatch,
systemic verifier divergence, corrupted evidence, unauthorized input, budget
exhaustion, or primary-token missingness. Do not modify arms, tasks, margins,
denominators, or endpoints in response to interim outcomes.
