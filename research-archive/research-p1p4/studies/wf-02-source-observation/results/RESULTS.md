# WF-02 per-run results

Development-only: 3 tasks, 12 fixed positions, 6 prearranged pairs. Repetitions are not additional tasks.

| Task | Repeat | Arm | Run | Final acceptance | Requests/tools | Input | Cached (subset) | Output | Total | Wall seconds |
|---|---:|---|---|---|---|---:|---:|---:|---:|---:|
| W02-1 | 1 | T | WF02-01 | FAIL | 18/18 | 154125 | 136797 | 1547 | 155672 | 40.12 |
| W02-1 | 1 | T+V | WF02-02 | FAIL | 18/18 | 166608 | 147907 | 1412 | 168020 | 38.71 |
| W02-1 | 2 | T | WF02-08 | FAIL | 18/18 | 158258 | 140347 | 1536 | 159794 | 40.68 |
| W02-1 | 2 | T+V | WF02-07 | FAIL | 19/19 | 157314 | 142115 | 1611 | 158925 | 37.15 |
| W02-2 | 1 | T | WF02-04 | FAIL | 19/19 | 152279 | 134606 | 1572 | 153851 | 40.47 |
| W02-2 | 1 | T+V | WF02-03 | FAIL | 19/19 | 156746 | 141721 | 1670 | 158416 | 38.59 |
| W02-2 | 2 | T | WF02-09 | FAIL | 18/18 | 154438 | 137381 | 1554 | 155992 | 40.32 |
| W02-2 | 2 | T+V | WF02-10 | FAIL | 19/19 | 156058 | 139563 | 1474 | 157532 | 36.83 |
| W02-3 | 1 | T | WF02-05 | FAIL | 19/19 | 160527 | 142481 | 1553 | 162080 | 40.51 |
| W02-3 | 1 | T+V | WF02-06 | FAIL | 18/18 | 149525 | 132230 | 1391 | 150916 | 39.63 |
| W02-3 | 2 | T | WF02-12 | FAIL | 19/19 | 158064 | 140395 | 1535 | 159599 | 37.85 |
| W02-3 | 2 | T+V | WF02-11 | FAIL | 18/18 | 150398 | 134241 | 1519 | 151917 | 34.50 |

## Full accounting

RESULTS.json contains each disposition, unchanged/changed revision, impact submission (null means absent), tool names/rejections, observation revisions, delivered source/diagnostic/observation bytes, host CPU/wall, final build/test wall, setup wall, and actual provider usage. Byte counts are not provider tokens. Tiny signed child-CPU residuals near 1e-15 are floating-point subtraction noise; raw values are retained.

Validator: PASS. Errors: []

Totals: {"requests": 222, "tool_calls": 222, "observations": 0, "edits": 0, "input_tokens": 1874340, "cached_input_tokens": 1669784, "output_tokens": 18374, "total_tokens": 1892714, "source_bytes": 599818, "diagnostic_bytes": 0, "observation_bytes": 0}

Unstarted: 0. Actual billed currency cost unavailable (no invoice/verified price); do not substitute token counts for a currency bill.
