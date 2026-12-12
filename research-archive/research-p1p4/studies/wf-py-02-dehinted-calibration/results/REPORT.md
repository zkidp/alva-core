# PY-CAL-02 dehinted Python familiarity calibration result

## Disposition

`ROBUST_PYTHON_ACTION_SIGNAL`

The single authorized fresh run made one accepted source edit and no rejected
edits. It then ran both `check` and the host-owned independent `test`; W02-1,
B1-B11, and C1-C11 all passed. This is a developmental familiarity signal, not
evidence of Python superiority and not a formal cross-language comparison.

## Frozen dehint and zero-model qualification

Only the task-revealing `topological_order` docstring changed relative to the
PY-CAL-01 fixture. Executable ASTs, file structure, and the seven-tool surface
were identical. B1-B11 and C1-C11 passed twice deterministically, while the
W02-1 baseline failed for the same missing-dependency behavior. The fixture's
comments and docstrings contain no W02/task wording or missing/unknown
dependency policy hint. Zero-model validation made no generation calls.

## Single run

- Run: `PY-CAL-02`, W02-1, raw dehinted Python source
- Model: `gpt-5.6-luna`, reasoning `high`
- Stop/disposition: `MODEL_FINISHED`
- Requests / tools: 18 / 18
- Reads / searches: 12 / 1
- Edits: 1 attempted, 1 accepted, 0 rejected
- First edit: request 15; 43,024 actual cumulative tokens before that request,
  49,636 before edit dispatch, and 8,334 source-payload bytes before dispatch
- Check / test: 1 / 1, both PASS
- Invalid calls: 4, all explicit `INVALID_READ_RANGE`; host-adapter errors: 0
- Input counts: 18 measured successes, 0 fallbacks
- Actual usage: 69,034 input, 59,797 cached input, 2,046 output, 71,080 total
- Revisions: `232c4c84708c4542212166bf83d4bc26ce9890311286f669d090cb219b3911f8`
  to `931518e82ad60c0ea3a3c8525ad18bfb8ed75fbbe1dcb44624193e8509d8ea45`
- Acceptance: W02-1 PASS; B1-B11 PASS; C1-C11 PASS

The final (18th) request was admitted with 44,422 request bytes, 7,653 measured
next-input tokens, 63,323 cumulative actual total tokens, and an 8,192-token
output reserve. Projected budget use was 79,168 of 240,000 tokens. Cached input
was retained in the actual provider accounting and was not subtracted.

Exactly one model run was executed. There was no retry, replacement, second
run, or automatic cross-language comparison.

## Evidence

The private archive is `PY-CAL-02-EXECUTION.zip`, SHA-256
`7e586986001de382f48b9b3d839d10bce1cbbbff426ddf249a4078eb23d01479`
(257,293 bytes; 124 ZIP entries). It contains the raw requests, responses,
accounting, tool records, final source, and host-owned acceptance results.
