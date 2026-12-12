# Efficiency evidence

## Strongest current evidence

EFF-01 directly observed three linked developmental mechanism endpoints under a prospectively frozen treatment and complete 24-pair denominator:

- fewer model-mediated mechanical-edit requests (median 5.5 to 1);
- earlier stable mechanical closure (median request 18 to 12);
- more requests remaining after closure (median 5 to 10.5).

It also observed lower provider requests, total tokens, median task tokens, output tokens, and wall time. Those cost reductions were secondary and not powered as confirmatory endpoints.

SYNTH-02 independently established the design rationale from frozen failures: seven of eight semantic-hole failures followed the full observable A-F path after extensive mechanically deterministic work. It did not itself test treatment utility.

SS1 supplies separate in-scope evidence that a compact representation can reduce token burden while retaining correctness in its formal population. CL-MECH-03/REP/04 show the counter-boundary: repeatedly injecting a static outline had a large accounting footprint and only partially replicated action timing. Compactness is therefore not inherently economical; delivery and the work actually removed matter.

## Endpoint separation

| Endpoint | Current status | What it does not imply |
|---|---|---|
| Work compression | Developmental mechanism observed in EFF-01 | Better reasoning or correct semantic choices |
| Safety / validity | No observed EFF-01 safety regression | Zero risk outside frozen tests |
| End-to-end correctness | Uplift not established | Cannot be inferred from the first two endpoints |

## Confirmatory candidate

The program supports designing, but not executing, an efficiency confirmatory study. The preferred primary endpoint is **model-mediated mechanical-edit request count per task**. It is closest to the proposed work-allocation mechanism, is auditable from model/tool traces, and is less dependent than token totals on provider accounting and cache implementation. This rationale is scientific and measurement-based; it is not selected because its EFF-01 contrast was largest.

Provider tokens per task and stable-mechanical-closure request ordinal remain secondary endpoints. The former measures operational cost but is provider-specific; the latter is mechanistically useful but depends on a carefully frozen closure definition and may be censored at termination.
