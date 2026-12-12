# Success–Failure Contrasts

All contrasts are descriptive and use frozen formal rows.

## RQ2

| Group | Sessions | Transitive parameter threading present | Final compiler | Final structure | Final behavior |
|---|---:|---:|---:|---:|---:|
| R failures, S02/S07 | 49 | 49 | 49 | 49 | 0 |
| Same-stratum R successes | 23 | 0 | 23 | 23 | 23 |
| S paired to R failures | 49 | 0 | 49 | 49 | 49 |
| S paired to R successes | 23 | 0 | 23 | 23 | 23 |

The pattern has complete separation within this bounded census. It is still post-hoc, and its label is deliberately structural rather than causal. The success controls rule out the weaker claim that this was simply the normal edit shape for all R sessions in S02/S07.

The exact edit reversal appears in only one R failure and therefore is not a recurring discriminator. Budget exhaustion appears in none of the 49 failures. Compiler feedback loops are not supported as the dominant explanation because the final states compile and 46/49 failures use only one model-directed check.

## RQ3

| A recovery outcome | Groups | Recovery changed authoritative state | Final correct |
|---|---:|---:|---:|
| Recovery operation succeeded, final correct | 139 | 139 | 139 |
| Recovery operation succeeded, final incorrect | 75 | 8 | 0 |
| …of which no state change | 67 | 0 | 0 |

Within the 43 negative paired contrasts, A has no recovery state change in all 43; G is correct in all 43. Seven G counterparts use a state-changing recovery and 36 require no recovery. The observable no-state-change signature therefore distinguishes the selected A failures from their matched successful G groups.

This comparison does not imply that every state change is correct: eight other A recoveries changed state and still failed. The control supports a necessary distinction—operation completion versus restored program obligations—not a sufficient recovery recipe.

## Floor context

S08 is excluded from mechanism contrasts. Both arms score zero, so its 9 tasks and 54 writer sessions per arm contain no between-arm correctness information. It may be cited only as evidence that some conflicts remain beyond both mechanisms.
