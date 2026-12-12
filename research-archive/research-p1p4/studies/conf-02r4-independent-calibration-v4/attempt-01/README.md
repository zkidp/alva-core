# CONF-02R4 attempt 01

The protocol owner's representation clarification supersedes the historical
preflight HOLD without changing IR07 or the V4 population. The parent directory
retains that HOLD and its empty, not-executed records unchanged. This directory
contains the new complete execution attempt from slot 001.

Execution host: `zip`, `<lan-host>`. Private run root:
`/srv/alva/execution/conf-02r4-attempt-01`. Private V4 pool remains at
`/srv/alva/execution/conf-02r3-ir07-v4/private`.

`execution_host.py` delegates to exact frozen `execute_slot`; it adds only
transport-count receipts, closed-slot archive checks and operational progress.
Each slot retains the frozen fresh workspace and provider context. No automatic
retry or resume is implemented. A terminal infrastructure failure stops the
schedule. Credentials travel through encrypted stdin and reside in process
memory; no remote credential file is created.

`health.py` reports only completion, provider top-level status, token usage and
archive integrity. It never reads scientific result/classification fields.
Raw bodies are parsed only for allowed top-level accounting metadata, never
output item contents. Do not read slot result.json until all 480 slots close.

After all slots close, derive CTRL-only template metrics and all prespecified
threshold combinations, retain all three-arm calibration cells for future power,
and create the CONF-03 input freeze. No threshold, delta, power, formal task or
formal-execution selection is authorized here.
