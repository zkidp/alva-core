# WF02-COMMON-DEV-01 result

This is the single authorized W02-1 / T development integration, not a comparison. It used Core `2155aee86bc93b824d9ac6c57c51c2f72e519e25`, application `49baab047cc749b3650404fcebc24f2724e3278e`, binary SHA-256 `9358d6f67d66d7ff145d7dcd25040a48cdf517d048f51016f959e3226e9f4215`, and the prompt-synchronized Research execution commit `a2ac7d32290ad94251a02b829f1e2d19ea96fb99`.

The outcome is `FAIL / TOKEN_ADMISSION_CAP`. The model made no edit attempt. The initial and final source revision were both `24877a742e767772abbb4143c9ab067bf47045fe7db9658d2a958afc032df8df`. It issued one successful source `check`, but did not enter agent-directed build or test. Independent final build passed; the W02-1 acceptance failed with `missing dependency must reject`; the B1-B11 and C1-C11 regressions both passed.

There were 21 generation requests and 21 dispatched tool calls. The input counter was called independently 22 times: all 22 were measured successfully and none used fallback. For the 21 sent requests, measured input and provider-returned input were exactly equal at 219,190 tokens. Provider usage was 219,190 input, 197,991 cached input (retained within input/total), 2,407 output, and 221,597 total tokens.

Request 22 was not sent. Its last admission calculation was: 100,345 serialized request bytes; 21,497 measured next-input tokens; 221,597 cumulative actual total tokens; 8,192 output reserve; projected use 251,286 against the frozen 240,000-token limit. The independent 131,072-byte cap was not the stopping gate.

The run made 18 reads. Fifteen were valid and three were rejected with `INVALID_READ_RANGE`: `src/engine.alva` requested `line_count=150`, and `src/model.alva` requested `line_count=120` and `line_count=103`; the returned legal range was 1-100 in every case. One separate `search("has_cycle")` call failed in the host with `AttributeError: 'list' object has no attribute 'get'`. These failures are retained and were not converted into incidents or repaired during the run.

No impact record was submitted, before or after editing, and none was backfilled. T exposed no `observe` tool.

Before the operative request sequence, sandbox initialization stopped pre-request because the frozen sandbox expected Cargo under `/root/.cargo`, while this WSL installation kept it under `$HOME/.cargo`. This produced zero provider/model calls. An environment-only path mapping made the already-installed runtime visible at the expected path; no research or product bytes, task, prompt, budget, tool contract, or source were changed. The initialization evidence and operative evidence are both retained in the archive. No provider request was retried, no replacement run was made, and no additional run was appended.

The private archive is `WF02-COMMON-DEV-01-EXECUTION.zip`, SHA-256 `1775678ee518aa3dabcf4ec0a66ada59690157eb5a9ec8da019cf49eb743c563` (527,472 bytes; 173 entries). It contains the raw request, response, tool, accounting, final source, and independent verification records. Cargo caches and generated build directories are excluded; the final verification record is included.
