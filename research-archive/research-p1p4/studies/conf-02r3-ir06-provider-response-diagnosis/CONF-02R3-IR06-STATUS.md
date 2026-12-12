# CONF-02R3 IR06 status

`HOLD_CONF_02R3_IR06_RAW_PROVIDER_RESPONSE_NOT_RETAINED`

The frozen archive SHA-256 is verified, but the target raw provider response for slot `004`, request `002` is absent from both the archive and its retained file manifest. Only the request's token-count record and the generic infrastructure-HOLD record were retained.

Consequently IR06 cannot extract the provider status, output type, usage, incomplete reason, error fields, HTTP status, or request ID, and cannot assign any response-shape root-cause class without inference. The frozen runner rejects a non-`completed` or non-list response inside `Provider.generate` before the response record is written. This explains the evidence gap but does not establish what the provider returned.

- provider calls: `0`
- input-token API calls: `0`
- calibration slots: `0`
- scientific outcomes inspected: `0`

No runner amendment or V4 generation is authorized by this record.
