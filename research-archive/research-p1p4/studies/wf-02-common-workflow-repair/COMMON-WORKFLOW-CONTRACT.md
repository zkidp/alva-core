# WF-02 common workflow repair

This additive development package does not alter or reinterpret the frozen
twelve-run WF-02 comparison. Its results, original configuration, tool source
bindings and private archive remain unchanged. The 43 invalid read calls remain
ordinary invalid arguments, not incidents.

## Common T/T+V interface

Both future arms import the same core `source_workbench.py` and its
`common_parameters()` schemas. Read uses a one-based in-file `start_line` (line
1 for an empty file) and `line_count` 1..100. Invalid responses identify the
bad arguments and legal ranges. Successful pages identify requested/actual
ranges, total lines, EOF and the next page. Explicit envelope truncation retains
page metadata, byte size and digest; omitted text is never represented as read.

`submit_impact` is optional bookkeeping. It may be recorded once, before or
after editing, but its absence does not reject an otherwise authorized `edit`.
No historical impact statement is synthesized.

## Budget units and request lifecycle

The future runner records four distinct quantities:

1. serialized Responses request UTF-8 bytes, used only by the byte safety cap;
2. next-request input tokens from `POST /v1/responses/input_tokens`, or an
   explicitly labelled non-measured estimate if that endpoint is unavailable;
3. cumulative actual `usage.total_tokens` from completed Responses calls;
4. the configured maximum output-token reserve.

Admission is `actual cumulative total + counted/estimated next input + output
reserve <= total budget`, with the independent request-byte cap also satisfied.
Cached input remains a subset of actual input and is never subtracted. Actual
usage is never reset. Counter calls, success/failure, latency and fallback are
recorded separately from model-generation requests. The fallback is a UTF-8
size proxy, explicitly not provider token measurement and not guaranteed exact.

Only a complete authorized response may supply actions. Those actions drain in
their returned order after response usage is recorded; request/token admission
controls only the next provider request. Tool/wall gates, duplicate call IDs,
argument and workbench safety checks remain. A new stale/concurrent-source
conflict stops the old response tail. Incomplete responses dispatch nothing.

No compaction, new semantic operation, forced observation, enlarged resource
authorization, model execution, paper change or historical evidence rewrite is
part of this package.
