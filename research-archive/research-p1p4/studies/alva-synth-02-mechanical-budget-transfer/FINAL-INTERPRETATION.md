# Final Interpretation

Disposition: **MECHANICAL_OFFLOAD_BUDGET_TRANSFER_DESIGN_CANDIDATE**.

All seven predeclared gates passed. The eight semantic-hole failures all reached stable mechanical closure; their median closure was request 21, leaving a median of three requests. Their median number of model-mediated mechanical-edit requests was 7.5. The frozen shadow operator handled a median 50 mechanically modeled relations for these failures and created a median 4 typed holes. All eight stopped at `MAX_REQUESTS`, and no frozen run was marked invalid because of a common-path or harness defect.

The allowed bounded conclusion is: the frozen baseline trajectories exhibit the pathway required for a prospective budget-transfer hypothesis—substantial model-mediated mechanical work precedes late mechanical closure, while semantic decisions remain unresolved near budget exhaustion.

## Evidence against or limiting the candidate

- One semantic-hole failure (`N5-B-L4-04`) retained six requests after mechanical closure, so the “little remaining budget” pattern is not universal.
- Successful runs are not a clean low-burden contrast: one closed mechanically at request 22 with two requests left, and their median mechanical work was six edit requests.
- Semantic edits can occur before mechanical closure; the evidence does not establish that semantic decisions were deferred solely by propagation work.
- The median request-compression upper bound is six, but it is structural and descriptive. It is not an estimate of saved requests.
- No treatment was run. Nothing here shows that `CHANGE_SIGNATURE` would save the upper bound, resolve typed holes, rescue a failure, or improve correctness.

The disposition authorizes only the design of a fresh prospective mechanism study. It does not reopen NEXT-05 calibration or ACT-01.

