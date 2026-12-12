# VNext-03 developmental comparison summary

Status: **CLOSED / EXECUTION PASS / NO OBSERVED IMPROVEMENT**

This was a developmental regression comparison on the reused SS3 S06/S07
formal tasks, not independent confirmatory evidence. The operative result is a
ceiling tie: OLD and NEW each achieved joint-intent correctness in 54/54
integrated groups. Every family-by-interleaving cell was 9/9 in both arms.
There is therefore no observed correctness gain attributable to
Intent-Preserving Recovery on this schedule.

## Operative results

| Arm | Joint intent | Recovery started | Recovery action succeeded | Invalid | Partial | Requests | Tokens |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| OLD | 54/54 | 0/54 | 54/54 | 0 | 0 | 1,058 | 2,114,334 |
| NEW | 54/54 | 54/54 | 54/54 | 0 | 0 | 1,157 | 2,888,293 |

NEW used 99 more operative provider requests (+9.36%) and 773,959 more tokens
(+36.61%). These are descriptive developmental costs, not confirmatory
estimates.

## Treatment delivery and incidents

Two additive harness incidents were frozen before their repairs. The first was
an actual-core replay mismatch for compatibility paths that temporarily edited
`alva.toml`. The second revealed that source reconstruction encoded rename as
delete/add, so stable-identity target rebinding was not delivered. The operative
S06 recovery replay instead constructed the concurrent rename through the
pinned NEW runtime's public `rename_entity` operation. All 18 affected NEW
groups then reported `target_rebinding = renamed` and current target
`demo.logic.new_name` before recovery.

Across the complete run there were 2,388 actual Responses API requests,
including 173 requests superseded by the two frozen incidents. All 2,388 raw
response hashes verified and every returned model was `gpt-5.6-luna`. Total
actual provider usage was 5,595,320 tokens and USD 0.82355486.

## Decision

The implementation reached 54/54 without invalid or partial integration, but
the OLD baseline was also 54/54. VNext-03 therefore does not support an
effectiveness improvement claim. Batch patch remains deferred. Fresh
confirmatory validation remains not started; a later developmental schedule
would need non-ceiling baseline cases and must preserve authentic stable AIR
identity in treatment delivery.
