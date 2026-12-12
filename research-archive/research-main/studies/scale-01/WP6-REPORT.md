# SCALE-01 WP6 terminal report

**CLOSED_INCOMPLETE.** The original Linux executor ran the first 27 of the
36 scheduled slots. DeepSeek returned HTTP 402 during slot 27. The response
supplied no reported usage. The ledger preserved the unresolved attempt and
stopped new scheduling. Slots 28–36 remain unstarted.

| Recorded disposition | Slots |
| --- | ---: |
| Published, independently verified and reopened | 24 |
| Observation limit | 2 |
| Infrastructure outcome unknown | 1 |
| Unstarted | 9 |

The ledger recorded 412 request attempts. 411 settled for a known total of
10,632,599 reported tokens. The remaining attempt has unknown usage. Every
recorded request reconciled to its ledger row and all 27 recorded first request
hashes matched the pre-registered hashes. The raw receipts and ledger snapshot
are in the private archive identified by [the result manifest](WP6-RESULTS.json).

The O3 evaluator returned `INELIGIBLE / INCOMPLETE_OR_NONMATCHING_SCHEDULE`.
The incomplete batch supplies no registered N/T0/T1 spending decision. WP7
remains unstarted. The freeze and the original ledger were preserved. The
study's interpretation is limited to agent cost in highly repetitive codebases.
