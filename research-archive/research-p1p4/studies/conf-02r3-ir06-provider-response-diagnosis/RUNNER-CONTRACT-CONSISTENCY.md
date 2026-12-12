# Runner contract consistency

The frozen implementation contains two different non-completed-response rules:

- `Provider.generate` raises `PROVIDER_RESPONSE_CONTRACT` unless `status == completed` and `output` is a list.
- `Slot.drain` maps `status != completed` to the ordinary terminal `MODEL_RESPONSE_INCOMPLETE`.

The provider check occurs first. The response archive is written only after `Provider.generate` returns, so its exception prevents both archival and the later `Slot.drain` mapping.

Whether the actual response would have been accepted by `Slot.drain` cannot be determined because its status and output type were not retained. Conditionally:

- any non-`completed` status would have produced `MODEL_RESPONSE_INCOMPLETE` before output-item processing;
- `completed` with a non-list output would not have a defined safe mapping in the frozen drain loop.

This is a static runner inconsistency and an evidence-capture ordering gap. It is not evidence that the actual provider response was `incomplete` or otherwise API-valid.
