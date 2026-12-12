# CL-PILOT-02 developmental result

Disposition: `ALVA_ACTION_WITH_CORRECTNESS_GAP`.

This is a practical raw-source cross-language developmental pilot, not a language-superiority experiment. No significance test was performed.

| Task | Language | Action loop | Edits accepted/rejected | First edit request | Pre-edit tokens | Pre-edit unique bytes | Relevant coverage | Check/test calls | Task | B1-B11 | C1-C11 | Total tokens | Stop |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|---:|---|
| W02-1 | ALVA | true | 3/0 | 19 | 130094 | 35663 | 1.000 | 1/0 | COMPILE_FAIL | COMPILE_FAIL | COMPILE_FAIL | 215177 | TOKEN_ADMISSION_CAP |
| W02-1 | Python | true | 1/0 | 11 | 24025 | 7425 | 1.000 | 1/1 | PASS | PASS | PASS | 47195 | MODEL_FINISHED |
| W02-2 | ALVA | true | 1/0 | 23 | 189288 | 38356 | 0.965 | 0/0 | COMPILE_FAIL | COMPILE_FAIL | COMPILE_FAIL | 230341 | REQUEST_CAP |
| W02-2 | Python | true | 2/0 | 12 | 32996 | 7486 | 1.000 | 1/1 | PASS | PASS | PASS | 87391 | MODEL_STOP |
| W02-3 | ALVA | true | 3/1 | 19 | 136113 | 34907 | 0.974 | 0/0 | FAIL | PASS | PASS | 221022 | TOKEN_ADMISSION_CAP |
| W02-3 | Python | true | 1/0 | 12 | 29004 | 7425 | 1.000 | 1/1 | PASS | PASS | PASS | 55258 | MODEL_FINISHED |

All six slots used fresh sessions and source checkouts. CL-PILOT-01 slot 1 is excluded from every total. The common-host repair had zero host/adapter defects in this wave.

The classification reflects that ALVA entered the edit loop on all three tasks, while Python passed all three task and regression evaluations and ALVA did not pass final task correctness. It does not establish intrinsic language causality or statistical superiority.
