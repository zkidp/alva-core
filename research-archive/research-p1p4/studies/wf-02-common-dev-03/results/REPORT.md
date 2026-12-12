# WF02-COMMON-DEV-03 result

This single language-familiarity developmental control ended `FAIL / TOKEN_ADMISSION_CAP` with zero edit attempts. Under the frozen decision rule, its disposition is `RAW_SOURCE_WITH_PRIMER_STILL_ACTION_POOR`. This does not prove that language familiarity is immaterial; it shows that this fixed task-independent primer did not produce an edit in this one run. No semantic-view condition or Python adapter was started.

The agent made 21 generation requests and 21 tool calls: one revision and 20 reads, with no search, edit, check, build or test action. Six reads requested line counts above the unchanged 100-line maximum and received structured `INVALID_READ_RANGE` results. There were no host or adapter errors.

The frozen primer is 2,277 UTF-8 bytes with SHA-256 `38e801f71d479ae5f555fc1aaa91c0ce959895d2527c84b753f365d9470ffddd`. Paired measured counts found an incremental 566 input tokens in every request/candidate count (ordinals 1-22). Across the 21 sent requests, that is 11,886 incremental tokens. All 44 input-count API calls succeeded: 22 full requests and 22 identical requests with only the exact primer bytes removed. No fallback was used, and only the full count controlled admission.

Actual provider usage was 211,634 input, 191,976 cached input, 1,417 output and 213,051 total tokens. Request 22 was not sent: 213,051 cumulative actual + 20,157 measured next input + 8,192 output reserve = 241,400, above the frozen 240,000 limit. Its 83,770 request bytes were below the independent byte cap.

Initial and final source revisions were identical. Independent build passed; W02-1 acceptance failed with `missing dependency must reject`; B1-B11 and C1-C11 passed. No impact was recorded or backfilled.

The raw archive is `WF02-COMMON-DEV-03-EXECUTION.zip`, SHA-256 `9ef4d56ad91d4855e8d9aa4378da0bb51841df00e5a6acb2c36acee72cba69f5`. No retry, replacement, second run or follow-on condition was executed.
