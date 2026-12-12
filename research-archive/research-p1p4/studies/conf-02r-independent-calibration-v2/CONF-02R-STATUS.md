# CONF-02R — Independent Calibration Execution on Fresh Executable V2 Pool

`HOLD_CONF_02R_TOKEN_COUNTER_AUTHENTICATION_FAILED`

- Research start: `b304bbec87422c0921015c860562a7bab1ab859d`
- Frozen schedule: `480` slots
- Unique slots started: `1`
- Unique slots disposed: `1` (`INFRASTRUCTURE_INVALID`)
- Slots not started: `479`
- Input-token counter calls: `2` (original plus the one frozen same-slot infrastructure retry)
- Provider generation requests: `0`
- Provider tokens: `0`
- Scientific outcomes: `0`

The authoritative Linux preflight passed after exact frozen deployment dependencies were provisioned. Slot 001 then failed closed at the first frozen input-token counting call with HTTP 401. The sole allowed same-slot retry, made before any provider response content, failed identically. Both attempts and the earlier pre-provider deployment log are retained append-only in the private execution vault.

No fallback counting, additional retry, task replacement, threshold selection, formal generation, or formal execution occurred.
