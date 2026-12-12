# RR-01 Incident 01

Slot 001 was admitted once, but OpenAI Responses rejected the request before generation with HTTP 400 `invalid_function_parameters`. The frozen `recover_operation.operation` nested object schema does not declare `additionalProperties: false`, which is required by the provider for a strict function schema.

This is a reproducible common execution-contract defect, not a model or task failure. Slot 001 is preserved without retry or replacement; slots 002–048 were not started. Correcting the frozen schema requires a separately authorized additive incident process. No scientific outcome or arm effect was inspected.
