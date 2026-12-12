# Behavioral feedback specification

`B0` runs no automatic behavioral verifier. The model may call `test` and receive the ordinary raw public-verifier output. The model-facing `test` result contains no hidden acceptance or regression rows; those remain in a separate host-only terminal evaluator.

`B1` runs the exact public verifier after an accepted edit only when the ordinary check passes, and appends its bounded raw result to the edit response.

`B2` uses exactly the same trigger and public-verifier execution as B1, but appends only the deterministic compact closure summary defined in `COMPACT-PROVENANCE-SPEC.json`.

The compact representation contains only status, pass/total counts, failed public probe IDs, public failure codes, and bounded expected/actual facts already present in the raw public event stream. It may not name files/functions, infer causes, suggest repairs, expose a reference solution, or incorporate hidden acceptance evidence.

Invalid source is retained and remains repairable, but does not trigger behavioral verification. Subsequent accepted/check-valid edits recompute the public closure vector, so failures may shrink or grow according to actual execution.
