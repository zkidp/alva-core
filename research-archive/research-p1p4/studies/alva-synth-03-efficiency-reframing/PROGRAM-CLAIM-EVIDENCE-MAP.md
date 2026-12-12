# Program claim/evidence map

Every claim has exactly one disposition. `SUPPORTED_IN_SCOPE` is bounded to the named frozen population, implementation, model, and execution environment. `MECHANISM_OBSERVED` and `DIRECTIONAL_ONLY` are not confirmatory effect claims.

| ID | Candidate claim | Classification | Main evidence boundary |
|---|---|---|---|
| A | Structured/semantic representation improves final correctness | `NOT_SUPPORTED` | SS2, CL, and CLOSE do not support a program-wide uplift |
| B | Compact semantic representation reduces interface/token burden | `SUPPORTED_IN_SCOPE` | SS1 co-primary passed; not general to every projection |
| C | Transactions improve task correctness | `NOT_SUPPORTED` | P3-01/P3-03 utility not established |
| D | Automatic diagnostic/behavioral feedback improves correctness | `NOT_SUPPORTED` | CL-MECH-02 and P3-05 produced no correctness gain |
| E | Failure-grounded repair evidence improves correctness | `NOT_SUPPORTED` | REC-01: 22/21/22 across arms |
| F | Dynamic closure ledger improves correctness | `NOT_SUPPORTED` | CLOSE-01: 23 baseline vs 19 treatment |
| G | Mechanical offload improves correctness | `DIRECTIONAL_ONLY` | EFF-01: 4 vs 6; frozen gate failed |
| H | Mechanical offload reduces model-mediated mechanical work | `MECHANISM_OBSERVED` | Mechanical-edit median 5.5 vs 1 |
| I | Mechanical offload reaches mechanical closure earlier | `MECHANISM_OBSERVED` | Closure request median 18 vs 12 |
| J | Mechanical offload leaves more budget after closure | `MECHANISM_OBSERVED` | Requests remaining median 5 vs 10.5 |
| K | Mechanical offload reduces provider/token burden | `DIRECTIONAL_ONLY` | Total tokens -4.6978%; unpowered secondary |
| L | Mechanical offload preserves tested safety | `SUPPORTED_IN_SCOPE` | No observed frozen safety regression |
| M | Mechanical offload increases semantic closure | `DIRECTIONAL_ONLY` | 4 vs 6; not a correctness proxy |
| N | Efficiency reliably transfers to correctness | `NOT_SUPPORTED` | EFF-01 utility gate failed |
| O | CL results establish language superiority/familiarity cause | `NOT_SUPPORTED` | Developmental, non-causal comparison |
| P | Static projection gives consistent net navigation economy | `FALSIFIED_IN_TESTED_SCOPE` | Partial replication and repeated-cost displacement |
| Q | Tested on-demand navigator gives net economy | `FALSIFIED_IN_TESTED_SCOPE` | 0/3 net-economy pairs |
| R | Explicit transaction lifecycle burden is negligible | `FALSIFIED_IN_TESTED_SCOPE` | 34.0% of S1 tool calls were lifecycle management |
| S | Transparent substrate improves agent utility | `NOT_SUPPORTED` | P3-03 mixed, 2/6 vs 1/6 |
| T | Automatic behavioral feedback changes timing | `MECHANISM_OBSERVED` | Earlier in 4/6 P3-05 pairs |
| U | Construction/atomic closure suffices for behavioral closure | `FALSIFIED_IN_TESTED_SCOPE` | Repeated check-valid/commit-valid task failures |
| V | ALVA uniquely causes offload gains vs refactoring tools | `NOT_TESTED` | No conventional semantic-operation comparator |
| W | SS1 compact delivery retained correctness and reduced tokens | `SUPPORTED_IN_SCOPE` | Both formal co-primary tests passed; safety sentinel HOLD remains |

The machine-readable file contains the exact evidence and boundary text for each row. No heterogeneous results are pooled into a formal effect sample.
