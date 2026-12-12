# CONF-02R2 status

`HOLD_CONF_02R2_PUBLIC_VERIFIER_WITHOUT_CURRENT_CHECK_PASS`

Preflight passed 22/22. The new complete attempt began at frozen slot 001 and then stopped fail-closed when the frozen event runtime rejected a public-verifier event without a current check-pass state. This is a common execution-contract/infrastructure defect; no retry or in-place repair occurred.

- scheduled slots: 480
- disposed slots: 1 infrastructure-invalid
- scientifically evaluable slots: 0
- not started: 479
- input-token counter calls: 3
- provider generation requests: 3
- provider total tokens: 3228
- retry count: 0
- scientific outcome summaries: not produced
- threshold selection: not performed
- formal work: not performed

All raw bytes remain in private server evidence and are bound by `CALIBRATION-RAW-MANIFEST.json`. No raw trajectory or secret is committed.
