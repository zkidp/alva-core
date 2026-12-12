# WF02-COMMON-DEV-02 result

`WF02-COMMON-DEV-02` was one new W02-1 / T development integration, not a retry or replacement for DEV-01. The execution explicitly loaded `studies/wf-02-tool-result-delivery-repair/workflow.py` at SHA-256 `ff3eae72cb9e6c94314cfd5d6d735f016b3dba9a243090d9a2e6dd38e8ff8ed4`. The raw operative-binding record identifies `execute_call` as coming from that exact file. The two search calls delivered one nonempty list and one empty list without host or adapter error.

The final disposition is `TOKEN_ADMISSION_CAP`; independent verification is `FAIL`. The run issued 20 generation requests and 20 tool calls: 1 revision, 2 search and 17 read calls. It made no edit, check, build or test tool call. Consequently accepted and rejected edit counts are both zero, and there is no first-edit ordinal or pre-edit token value. No impact was recorded or backfilled.

One read at generation request 10 requested `line_count=130` for `src/engine.alva`. It was retained as the structured `INVALID_READ_RANGE` rejection with the legal 1-100 range. There were no other host errors and no adapter errors.

The input counter was called 21 times. All 21 counts were measured successfully; fallback count was zero. For the 20 sent requests, measured and provider-returned input were both 210,255 tokens. Actual usage was 210,255 input, 189,041 cached input, 2,182 output and 212,437 total tokens.

Generation request 21 was not sent. Its admission calculation was 212,437 cumulative actual tokens + 21,722 measured next input + 8,192 output reserve = 242,351, above the frozen 240,000-token budget. The serialized request was 99,958 bytes, below the independent 131,072-byte cap.

The initial and final source revision were both `24877a742e767772abbb4143c9ab067bf47045fe7db9658d2a958afc032df8df`. Independent build passed. W02-1 acceptance failed with `missing dependency must reject`; B1-B11 and C1-C11 both passed.

The private raw archive is `WF02-COMMON-DEV-02-EXECUTION.zip`, SHA-256 `8afca721e5811a26ddcebccbc9b04d18ef787c6e570e54fb8b6135ac51403a6b`. No second run, T+V run, retry, replacement or budget increase was performed.
