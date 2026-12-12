# VNext-04D post-response action-delivery replay

All 93 received-but-undispatched 04B calls were replayed from an exact reconstructed boundary with zero model calls. Original 04B outcomes remain unchanged.

## Overall

| Measure | Count |
| --- | ---: |
| Episodes reconstructed exactly | 93 |
| Delivered call returned ok | 93 |
| Authority changed | 4 |
| Commit succeeded | 4 |
| Commit succeeded and joint verifier passed | 4 |

## Direct action outcomes

| Outcome | Count |
| --- | ---: |
| CHECK_PASSED | 6 |
| COMMIT_SUCCEEDED | 4 |
| INSPECTION_SUCCEEDED | 44 |
| MUTATION_ACCEPTED | 39 |

## Stage denominators

| Stage | Returned calls | Successful direct result | Commit joint-correct |
| --- | ---: | ---: | ---: |
| I | 44 | 44 | 0 |
| M | 39 | 39 | 0 |
| C | 6 | 6 | 0 |
| K | 4 | 4 | 4 |

An inspection, accepted mutation, or passed check is not task completion. Only a delivered commit that succeeds and passes the unchanged host verifier directly demonstrates one-call completion at this boundary.

This replay bypasses only the completed provider request/token admission component for the already-returned call. It is counterfactual developmental evidence, not a revised 04B result and not a prospective estimate of a shipped policy. No next model request was made.
