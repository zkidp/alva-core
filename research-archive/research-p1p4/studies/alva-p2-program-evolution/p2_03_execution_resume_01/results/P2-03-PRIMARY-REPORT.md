# P2-03 Primary Continuous Chains — Resumed Final Result

All four project/policy chains failed at E01. Each correct prefix length is 0; each first failed transition is its project's E01; no chain achieved all-eight success.

| Project | Policy | Correct prefix | First failure | All 8 |
|---|---:|---:|---|---:|
| store_split | S0 | 0 | STORE-E01 | false |
| store_split | S1 | 0 | STORE-E01 | false |
| build_system | S0 | 0 | BUILD-E01 | false |
| build_system | S1 | 0 | BUILD-E01 | false |

Four primary sessions were executed. Slot 1 retains its original five provider attempts and was not rerun. The other 28 primary slots are `NOT_RUN_CHAIN_STOP`.
