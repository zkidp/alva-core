# CL-PILOT-01 preparation and execution status

## Disposition

`HOLD_CL_PILOT_01_COMMON_HOST_DEFECT`

Preparation completed successfully, but the fixed six-slot execution stopped
during slot 1 under the predeclared common-host defect rule. No later slot was
started and slot 1 was not retried or replaced.

## Preparation

- ALVA and Python: B1-B11 PASS; C1-C11 PASS.
- Both baselines: W02-1, W02-2, and W02-3 expected behavioral FAIL.
- No task-revealing comment/docstring hit.
- Exact common model surface: revision, read, search, edit, check, test, finish.
- Both real hosts passed revision, nonempty/empty search, read, reversible edit,
  stale rejection, check, test, completed-only drain, duplicate, and resource
  gate checks.
- Six analysis-only dependency slices were frozen and measured with six input
  token counter calls; they were never model-visible.
- Preparation generation calls: 0.

## Slot 1 incident

`CLP-W02-1-ALVA` entered the action loop and made three edit attempts: two were
accepted and one was rejected. The first accepted edit occurred at request 21,
after 163,437 actual tokens before the request and 181,529 before dispatch. By
then 38,429 unique source bytes had been read and the frozen relevant slice had
100% byte coverage.

At request 23, a completed response returned an `edit` call containing
`revision`, `path`, and `old`, but omitted required `new`. The common Workbench
indexed the absent key instead of returning a structured invalid-argument
envelope. The adapter therefore emitted `UNEXPECTED_HOST_ADAPTER_EXCEPTION`
with `KeyError: 'new'`, and the runner stopped at
`HOST_ADAPTER_EXCEPTION_HOLD`.

This is a common harness defect and a gap in the zero-model validation matrix,
not an ordinary task failure. The final source did not parse after the two
accepted edits, so task/B/C results are infrastructure-unknown. The incident
does not establish whether a correctly delivered third edit would have fixed
the task.

## Slot 1 accounting

- Generation requests: 23
- Input-token counter calls: 23 measured, 0 fallback
- Tool calls: 23
- Reads / searches: 18 / 1
- Edit attempts / accepted / rejected: 3 / 2 / 1
- Check / test calls from the model: 0 / 0
- Actual input / cached / output / total tokens:
  215,460 / 195,365 / 3,848 / 219,308
- Final stop: `HOST_ADAPTER_EXCEPTION_HOLD`
- Retry / replacement: 0 / 0

## Execution boundary

Only one of six frozen slots started. The remaining five are `NOT_STARTED`.
There is no cross-language result table or permitted developmental language
classification because the common host failed before the wave was complete.
No significance test, replication, semantic adapter, Core/language change, or
paper modification was started.
