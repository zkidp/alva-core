# CL-MECH-02 — Immediate Post-Edit Check Delivery Study

Disposition: `CHECK_DELIVERY_INSUFFICIENT_LATE_ACTION_DOMINATES`.

All six prespecified ALVA developmental slots completed without a common host defect. No retry, replacement, extra run, Python comparison, language change, or significance test occurred.

| Task | Condition | First edit req | Pre-edit tokens | Pre-edit unique bytes | Accepted/rejected | Auto checks | Directed check/test | Final check | Task | B/C | Total tokens | Stop |
|---|---|---:|---:|---:|---:|---:|---:|---|---|---|---:|---|
| W02-1 | C0 | 16 | 89,771 | 28,754 | 4/0 | 0 | 0/0 | FAIL | COMPILE_FAIL | COMPILE_FAIL/COMPILE_FAIL | 230,319 | REQUEST_CAP |
| W02-1 | C1 | 20 | 143,084 | 35,861 | 2/0 | 2 | 0/0 | FAIL | COMPILE_FAIL | COMPILE_FAIL/COMPILE_FAIL | 217,018 | TOKEN_ADMISSION_CAP |
| W02-2 | C1 | 23 | 174,120 | 29,784 | 1/0 | 1 | 0/0 | FAIL | COMPILE_FAIL | COMPILE_FAIL/COMPILE_FAIL | 209,769 | REQUEST_CAP |
| W02-2 | C0 | 19 | 148,633 | 38,356 | 1/0 | 0 | 1/0 | FAIL | COMPILE_FAIL | COMPILE_FAIL/COMPILE_FAIL | 229,643 | TOKEN_ADMISSION_CAP |
| W02-3 | C0 | 20 | 162,754 | 40,518 | 3/0 | 0 | 1/0 | FAIL | COMPILE_FAIL | COMPILE_FAIL/COMPILE_FAIL | 219,743 | TOKEN_ADMISSION_CAP |
| W02-3 | C1 | 20 | 138,031 | 29,232 | 3/1 | 3 | 0/0 | FAIL | COMPILE_FAIL | COMPILE_FAIL/COMPILE_FAIL | 218,507 | REQUEST_CAP |

C1 delivered ordinary compiler results after each accepted edit and preserved failed intermediate revisions. It did not produce a final construction-closure gain on W02-1 or W02-2. Both C1 construction runs entered editing late (requests 20 and 23), leaving little repair window.

The C1 automatic-check sequence was: W02-1 `PASS → E_PARSE_001`; W02-2 `E_PARSE_001`; W02-3 `E_DIAG/non-exhaustive → PASS → E_PARSE_001`. Every automatic result with a subsequent model request was byte-for-byte present in that next request. The W02-3 final edit occurred in request 24, so no next generation request existed for its final diagnostic.

Across all slots there were 139 generation requests, 142 input-token count calls, 138 model tool calls, 14 accepted edits, one rejected edit, six automatic checks, and zero host/adapter defects. Provider-reported usage was 1,301,252 input tokens (1,180,698 cached), 23,747 output tokens, and 1,324,999 total tokens. Automatic check delivery added 4,465 response bytes and 1,098 diagnostic bytes; it did not count against the model tool-call limit.

W02-3 is a behavioral control. Both final sources failed compilation, so its behavioral subcases were not executable; no behavioral correctness is inferred from compiler-check delivery.
