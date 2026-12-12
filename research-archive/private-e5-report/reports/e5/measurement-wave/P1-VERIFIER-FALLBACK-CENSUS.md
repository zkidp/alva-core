# P1 — Formal Verifier Fallback Census

**Label:** POST-CONFIRMATORY / EXPLORATORY.

All 1104 formal sessions were classified from frozen evidence.

| Status | Sessions |
| --- | ---: |
| NATIVE_PREDICATE_FAIL | 75 |
| NOT_APPLICABLE | 978 |
| VERIFY_CHECK_FAIL_PRE_ORACLE | 51 |

Sessions whose operative verifier contains the path-string oracle: 126 (candidates C028, C029, C030, C031, C032, C033, C035, C036, C037, C038, C040, C042, C043, C044, C046, C047, C048, C049, C050, C051). None of those sessions returned PASS; 75 show native predicate-level FAIL markers (the oracle cannot emit FAIL for a non-wv evidence path) and 51 fail `project check` before the fallback branch.

Fallback-entered = **0** across all 1104 sessions. Zero sessions were UNRESOLVED; classification is unique, so Stage P2 proceeded.
