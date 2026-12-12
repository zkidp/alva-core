# Missingness and invalidity specification

Infrastructure allowance strategy: **B — schedule exact N and accept power loss from true infrastructure invalidity**.

No pair is replaced after outcomes are observed. Scientific failures remain in the denominator.

| Event | Disposition |
|---|---|
| Provider service/transport failure before a complete attributable response, caused by common infrastructure | true infrastructure invalid |
| Common host/tool implementation failure preventing the frozen treatment from being delivered | true infrastructure invalid; hold affected wave |
| Uncertain execution state after an internal adapter exception | true infrastructure invalid; do not retry blindly |
| Frozen task prompt rejected by provider policy | scientifically valid `PROVIDER_PROMPT_REJECTED`, unless a separately evidenced common contract defect exists |
| Completed malformed model tool arguments | ordinary scientific noncompletion/error |
| Incomplete or unknown model response | no action dispatch; scientific noncompletion unless caused by evidenced common provider infrastructure failure |
| Ordinary exact-edit rejection or stale/conflict rejection | scientific trajectory event |
| `MAX_REQUESTS`, token/tool/wall limit, or voluntary model termination | scientific noncompletion |

Primary paired analysis includes every scheduled pair for which both arms have scientifically valid endpoint data. A pair with one or both truly infrastructure-invalid arms has missing paired primary data and is excluded only under this predeclared rule, with complete accounting. No silent retry, outcome-conditioned replacement, or budget reset is allowed.

EFF-01 had zero infrastructure-invalid positions; therefore no fixed overschedule allowance is added. The power calculation assumes the required valid-pair N and the execution plan accepts any attrition-driven power loss.
