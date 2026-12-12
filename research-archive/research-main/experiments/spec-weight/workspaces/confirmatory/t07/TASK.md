# Task: T07 — Maintenance store: persist a new derived field with full backward compatibility

> CONFIRMATORY-01 held-out suite · Wave 4 · Shape: persistence compatibility.
> You are maintaining an **existing correct system**; do not rewrite it from
> scratch. Change only what the task requires.

## Base (workspace)

The workspace contains a correct, deterministic equipment-maintenance module
(`t07.store`). Each maintenance record has an `id`, accumulated `hours`, and
a `status` (`active` or `retired`). The store is a line-delimited text
persistence format, one record per line:

```text
<id>:<hours>:<status>
```

`load` parses the store text (empty lines are ignored), `save` re-encodes it,
and `due` reports whether an active record needs service (`hours >= 200`).
Malformed lines are rejected explicitly with `E_T07_BAD_LINE: <line>`
(empty id, non-numeric or negative hours, unknown status, wrong field count).
The program is driven by `T07_SCENARIO` and `T07_STORE` (the store text) and
prints deterministic lines: `REC <id> <hours> <status>`, `DUE <id> <yes|no>`,
`TOTAL <n>`, or `LOAD_ERROR <error>`; an empty store prints `EMPTY`.

## Required change

Evolve the persistence format with a new derived field `last_service`
(hours at the last service):

```text
new format:  <id>:<hours>:<status>:<last_service>
```

Requirements:

1. **New data uses the new semantics**: `due` becomes
   `status == "active" AND hours - last_service >= 200`.
2. **Old data still loads**: legacy 3-field lines load with
   `last_service = 0` (default); their `due` result must be exactly the old
   rule (`hours >= 200`) — legacy data must **not** be misinterpreted as
   four-field data.
3. **Round-trip**: `save` always writes the new 4-field format; loading the
   saved text yields the same records.
4. **Malformed input is still rejected**: wrong field counts (including
   2-field lines), empty ids, non-numeric/negative hours or last_service,
   and unknown statuses all produce `E_T07_BAD_LINE: <line>`.
5. The `REC` / `DUE` / `TOTAL` / `EMPTY` output formats must not change.

## Verification

The hidden verifier drives the compiled program with `T07_SCENARIO` and
`T07_STORE` and checks exact output lines: legacy-store compatibility,
new-format parsing with the derived `due` rule, malformed-line rejection,
and round-trip consistency.

The workspace exposes only the program state and this task; the verifier is
not visible to you.
