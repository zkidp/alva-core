# CONF-02R-IR02 — Credential Provisioning Validation

`HOLD_CONF_02R_AUTH_RECOVERY_FAILED_TOKEN_COUNTER_HTTP_400`

- Parent IR01 HOLD: `5e2c014a912ebc72196060b1da38031bcfb234f0`
- Credential source: user-provided external secret file
- Credential present during probe: `YES`
- Secret committed: `NO`
- Secret retained on execution server: `NO`
- Synthetic input-token calls: `1`
- Frozen endpoint result: `HTTP 400`
- Provider generation requests: `0`
- Calibration slots: `0`

The probe used the frozen `Provider.count` and `provider_contract.counter_body` path with a non-calibration synthetic input. The endpoint did not return the required `response.input_tokens` object. No fallback counter, request mutation, second probe, calibration execution, or model generation was attempted.

HTTP 400 is not interpreted as proof that the credential or the frozen model/request contract is operational. CONF-02R2 remains unauthorized pending a separately reviewed recovery.
