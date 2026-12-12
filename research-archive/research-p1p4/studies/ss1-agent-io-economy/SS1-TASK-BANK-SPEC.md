# SS1 Task-Bank Specification

## Population and size

Create 160 fresh candidate tasks: 20 in each of eight strata. Treatment-blind
qualification admits exactly 120 formal tasks (15 per stratum), retains 24
reserves (3 per stratum), and retires the remainder. Candidate IDs, stratum,
domain, and ordering are committed before candidate content is authored.

| Stratum | Candidate | Formal | Reserve |
|---|---:|---:|---:|
| local behavioral edit | 20 | 15 | 3 |
| local bug fix | 20 | 15 | 3 |
| cross-function modification | 20 | 15 | 3 |
| cross-module modification | 20 | 15 | 3 |
| rename/refactor | 20 | 15 | 3 |
| signature-related change | 20 | 15 | 3 |
| effect/contract-related change | 20 | 15 | 3 |
| mixed coordination task | 20 | 15 | 3 |
| **Total** | **160** | **120** | **24** |

## Independent authoring roles

- Author A writes the authoritative task statement and obligation set without
  access to either arm schema, pilot outcomes, or formal seed.
- Author B receives frozen Author-A output and builds fixture, reference state,
  functional verifier, and wrong variants without model assistance.
- Reviewer C receives frozen A/B artifacts and applies admission gates without
  knowing arm labels or expected direction.
- Role identities, allowed inputs, and stage hashes are frozen before the next
  role sees a candidate.

Historical E4/E5 tasks may appear only in a separately labelled regression
bridge. They cannot enter the 160 candidates, 120 formal tasks, reserves,
calibration estimates, or confirmatory inference.

## Candidate requirements

Every candidate must:

- have a determinate target state and machine-executable verifier;
- require at least one meaningful edit but remain feasible under the common
  operation set;
- avoid arm-specific wording and operation names in the task statement;
- specify all normative obligations in title/body-equivalent authoritative
  evidence;
- include a canonical reference and targeted wrong variants;
- avoid dependence on network state, wall-clock date, secrets, or mutable
  external services;
- have identical initial bytes and verifier in both arms.

## Treatment-blind qualification

Qualification uses deterministic reference/wrong-variant checks and a small
fresh calibration sample that sees neutral interface aliases rather than V/C
labels. Admission requires:

- reference solution passes all obligations;
- each wrong variant fails its intended obligation and no unrelated gate;
- verifier determinism across three replays;
- both arm adapters can express every required action;
- no arm-specific fixture or verifier path;
- calibrated pooled success interval excludes a floor below 0.20 and a ceiling
  above 0.95 under the prespecified rule;
- no stratum-specific median interaction burden above the execution cap.

The exact floor/ceiling rule is evaluated on pooled, arm-masked pilot sessions
and cannot be changed after pilot outcomes. Pilot tasks and sessions are
excluded from confirmatory analysis.

## Replacement rule

Candidates are processed in frozen within-stratum order. The first fifteen passing
all gates enter the formal set; the next three form the reserve. If a formal
task becomes mechanically unavailable before execution, replace it with the
first frozen reserve in the same stratum and record the reason before any
outcome is inspected. Post-outcome replacement is forbidden.
