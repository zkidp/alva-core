# SCALE-01 registered model entry

`run_registered.py` runs the sequential Linux H3 `tool_service.ToolService`,
with frozen live schemas, prompt bytes, sealed public task input, and the
independent sandboxed evaluator. The host uses one shared private SQLite ledger
across stages. Raw test diagnostics stay in private receipts.

## Admission and frozen inputs

The CLI requires `--freeze`, `--freeze-sha256`, and the actual
`--gates MODEL-GATE.json` path. WP4 must have the signed task-blind review.
WP5 must record `TERMINATED_INSTRUMENT_UNUSABLE` and the pinned O2 decision.
H7 binds the existing private ledger identity, resolved-path hash, and balance.
WP7 additionally needs its other registered approvals and O3 recomputed from
the exact WP6 registration, schedule, and private receipts.

Run `freeze_wp6.py` on the original Linux executor against the approved Git
blobs and original H3 assets. It prepares 36 slots and validates source,
compiler, evaluator, H3, O3, runtime dependency hashes and schedule before
producing initial request hashes. Source hashes are of Git blob bytes, including
LF line endings where present. Treat the resulting manifest and schedule as
immutable after registration. The path-bound manifest is specific to this
executor, and carries hashes rather than sealed task or verifier text.

`--dry-run` validates both gates and bound assets and makes zero model
requests. For execution, also provide `--receipts` at a new private path and
`--study-ledger` at the H7-bound path. In code, call
`execute_registered(validated, receipts_path, ledger_path, transport=None)`.
The credential is obtained from the frozen environment variable only before
production transport construction. The transport cannot be scheduled without
a ledger and a reservation. The reservation is 1,048,576 input plus the frozen
output limit. Cached input remains part of provider totals and missing usage
holds the ledger. The first unresolved infrastructure outcome stops scheduling.
Each terminal slot receipt is flushed and fsynced without retries.

`wp6_o3.py` checks all 36 rows for ordered schedule identity, known usage and
independent correctness, then compares exact S4 integer products for N against
T0 and T1. Parity stops. Incomplete evidence and a zero-correct comparator leave
WP7 ineligible. An O3 PASS alone gives no WP7 execution authorization.

## Offline verification

From the Research root, add the pinned Core checkout root to `PYTHONPATH` and
run `python -B -m unittest discover -s studies/scale-01/runner`. The suite
includes the H4 baseline mismatch, entry binding and ledger admission
regressions. `probe_h4_repair.py` additionally checks the actual Linux reader
and publisher, including Native prepare before the first read and view expiry.
