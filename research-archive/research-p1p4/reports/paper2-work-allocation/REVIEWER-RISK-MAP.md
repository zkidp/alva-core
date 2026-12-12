# Reviewer attack map

| ID | Criticism | Severity | Evidence response / paper location | Resolved? |
|---|---|---:|---|---|
| R1 | Only 24 tasks | High | Report developmental scope and paired raw counts; ECO-00R quantifies confirmatory scale. Method/Threats | No; bounded |
| R2 | Generated, not real repositories | High | Diversity qualification gives 24 families/topologies, but external validity remains limited. Method/Threats | No |
| R3 | Only signature evolution | High | State mechanism is cross-entity deterministic propagation, not maintenance generally. Intro/Threats | No |
| R4 | Single primary model | High | Exact model/reasoning frozen; no cross-model generalization claim. Threats | No |
| R5 | No conventional refactoring comparator | Critical | Claim V is `NOT_TESTED`; concede conventional tools may deliver similar benefit. Discussion/Threats | No |
| R6 | Correctness did not reliably improve | Critical | Make this a boundary contribution: 4/24 vs 6/24, gate FAIL. Abstract/RQ3/Discussion | Yes, as scope not uplift |
| R7 | Why ALVA rather than compiler tooling? | High | Contribution is allocation and measurement; operator is a controlled instantiation, not unique ownership. Design/Discussion | Partly |
| R8 | Mechanical metric favors treatment by construction | High | Frozen classifier, request-level decomposition, closure timing/headroom, exact validation; acknowledge construct choice. Method/Threats | Partly |
| R9 | Tool availability changes behavior beyond compression | Medium | Paired task/model/budget and high adoption; mechanism cannot fully isolate schema/availability effects. Threats | No |
| R10 | Efficiency results are not confirmatory | Critical | Use `MECHANISM_OBSERVED`/`DIRECTIONAL_ONLY`; ECO-00R shows 1,080-pair requirement and no execution. Results/Threats | Yes, by bounded claim |
| R11 | Old generator had diversity defect | Critical | State it was detected before treatment execution and prospectively superseded by qualified Generator V2. Method/Threats | Yes for contamination; external limits remain |
| R12 | Overlap with Paper 1 | High | Paper 1 semantic-affordance focus; Paper 2 EFF-01 work-allocation focus; overlap matrix and fresh text/figures. Intro/Artifact statement | Yes if enforced |

The most dangerous reviewer misunderstanding is that the paper claims correctness improvement. The abstract, first page, core figure, RQ3, Table III, and conclusion must all independently prevent that reading.
