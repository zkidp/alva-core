# SCALE-01 WP6 completed under O4a

**O3 STOP. SCALE-01 execution closed. WP7 not started.**

The operative batch contains the first 26 frozen slots and the single O4a
continuation of slots 27–36. Slot 27 used a fresh workspace and its original
first request. All ten first-request hashes matched. The original interrupted
batch and its incomplete O3 result are preserved.

| Scale | Arm | Independently correct | Total reported tokens | Tokens per correct |
| --- | --- | ---: | ---: | ---: |
| S1 | T0 | 6/6 | 743,750 | 123,958.3 |
| S1 | T1 | 6/6 | 549,520 | 91,586.7 |
| S1 | N | 6/6 | 821,388 | 136,898.0 |
| S4 | T0 | 5/6 | 3,718,481 | 743,696.2 |
| S4 | T1 | 6/6 | 3,973,514 | 662,252.3 |
| S4 | N | 4/6 | 4,374,470 | 1,093,617.5 |

The frozen O3 calculation found that N cost more per correct completion than
both comparators on S4. S4 had one observation-limit stop
in T0, zero in T1, and two in N. The limit stops contribute to the token
numerators. All successful publications independently passed the frozen
checks and were reopened. The decision is a spending screen within this
pilot, with no statistical inference.

The continuation generated 177 requests and reported 4,096,800 tokens.
All continuation usage reconciled to the original shared ledger. The peak
tariff charge upper bound for the new requests was CNY 1.33882120, within
the opening CNY 9.99 guard and O4a's CNY 10 ceiling. The original 412 ledger
rows matched exactly. The 548,276 known tokens from the original interrupted
slot remain study spend and are excluded from the operative O3 rows. The
unresolved historical request retains unknown actual usage; its 1,114,112
token debit is a conservative provision charged against remaining study
budget. The bootstrap command initially failed its checksum check before
any credential or request was admitted; correcting the checksum literal
preceded the only provider execution.

The version record binds the provider's dated mapping and current published
model listing to DeepSeek-V4.1-Flash-1017. The frozen runner checked the
returned `deepseek-flash` alias, and the continuation retained additional
provider version metadata when present. The inference applies to the
documented model offering, highly repetitive codebases, the frozen task
sample and the observed resource limits.

## Manuscript-ready observation

In a 36-slot descriptive pilot on highly repetitive ALVA repositories,
the Native workflow did not meet the pre-registered spending criterion
at the largest scale. Native used approximately 1.094 million reported
tokens per independently correct completion against 0.744 million for T0
and 0.662 million for the indexed text baseline T1. Native completed
four of six S4 slots correctly, compared with five for T0 and six for T1.
The pilot resumed after a provider funding interruption under a registered
one-continuation rule. These observations concern the evaluated workflow
and task set and do not establish a general scaling law or a language-level
cost effect.

See [the machine-readable result](O4A-WP6-CONTINUATION-RESULT.json)
for the exact integer comparisons and private archive hash.
