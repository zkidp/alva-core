# Dataset B B-original Pre-Resolution Comparison Freeze

```text
status                    : PRE_RESOLUTION_COMPARISON_FROZEN
n                         : 186
exact class agreement     : 180/186 (0.967742)
Cohen's kappa              : 0.939249
detailed agreement         : 180/186
third resolution required : 6
initial records modified  : NO
```

The detailed comparator is conservative: any difference in extracted evidence
spans/obligation validity or modality, gate states, unresolved judgments, or
class enters the third-resolution set. Six workloads disagree on class; each of
those six also disagrees on lower-level obligation/gate structure. The
remaining 180 agree on every outcome-bearing dimension and therefore do not
require third resolution.

Class disagreements:

| workload | issue | adj-1 | adj-2 |
|---|---|---|---|
| B019 | koajs/koa#1973 | B | C |
| B055 | namsral/flag#38 | B | A |
| B079 | carrotsearch/hppc#26 | C | B |
| B131 | quic-go/quic-go#5772 | C | A |
| B132 | sigstore/sigstore#2352 | C | B |
| B184 | Keats/validator#360 | C | A |

## Frozen comparison

```text
f57c616015438aa845acd6265b2f5f9f160a477f2bc990eaf3e62172d7e78397  PRE-RESOLUTION-COMPARISON.json
d875ace072a36d76d972237b8e4cfa3b008dd0bd0d4a0b95dfc6f3278cdfa0bb  PRE-RESOLUTION-COMPARISON.md
```

## Stage boundary

```text
third adjudication          : NOT YET STARTED
third resolution set        : frozen disagreement set (6 records: B019, B055,
                              B079, B131, B132, B184; all 6 class-level)
Dataset B model evaluation  : NOT AUTHORIZED
compiler/core/capability    : NOT AUTHORIZED
```

Third adjudication will resolve the frozen disagreement set from authoritative
title/body and the frozen rules. It is not a majority vote and may not modify
the two initial records.
