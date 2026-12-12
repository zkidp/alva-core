# Budget termination: all scientific trajectories

POST-HOC / DESCRIPTIVE. No new success-only effect estimate.

| Provider / arm | Scientific | Submitted | TOKEN_CAP | Invalid |
|---|---:|---:|---:|---:|
| OpenAI Normal | 24 | 13 | 11 | 0 |
| OpenAI Compact | 24 | 13 | 11 | 0 |
| DeepSeek Normal | 23 | 4 | 19 | 1 |
| DeepSeek Compact | 24 | 4 | 20 | 0 |
| Total | 95 | 34 | 61 | 1 |

Slot 013 stays infrastructure-invalid before provider execution; its scientific outcome and usage are unavailable, not imputed. The paired analyses retain the original 47 complete session pairs and 12 OpenAI / 11 DeepSeek complete task pairs.

## Actual operative contract

`ProviderModel.query` computes cumulative provider-reported input + output. It rejects a NEXT request when already at 30 requests, 240,000 tokens, or 1,800 seconds. A serialized request-byte cap of 1,048,576 also applies. It does not count/reserve the next input. It does not reserve remaining total tokens against the next output: each payload keeps a fixed 8,192 maximum output. Thus the final total can exceed 240,000 without violating this specific admission implementation.

After a complete response, usage is recorded before action parsing. No second provider/token gate drops the actions. The environment still applies the 100-tool and wall limits, duplicate-call guard and command timeout. Incomplete/unknown provider responses do not become authorized actions. The exact runner/runtime hashes are in INPUT-BINDINGS.json. This description is of the executed code, not a proposed better budget rule.

65 scientific trajectories crossed the cumulative threshold on their final request: 61 subsequently terminated TOKEN_CAP and four submitted within the complete-response action drain. Those crossing requests dispatched 76 actions. The positive overruns range from 134 to 35,896 tokens, median 11,688. The ledger records pre/post usage and remaining headroom for every one of 1,455 scientific requests, not just these crossings. All observed request admissions started below 240,000.

Final patches were extracted and evaluated even after TOKEN_CAP; submitted status is not correctness. Per-slot patch hashes/bytes, terminal status, evaluation outcome and last admission are retained in BUDGET-SESSIONS.json. BUDGET-REQUEST-LEDGER.json retains input/cached/output/total separately without adjustment. No cap-terminated slot is discarded from the original analysis.

## Interpretation

This is a budget-limited study of a particular renderer and host, not unconstrained coding performance. Frequent capping constrains generalization to other budgets but does not demonstrate that a beneficial effect was masked. No extra-turn simulation, larger-budget extrapolation, Submitted-only estimate, or counterfactual success is calculated. The byte audit does not identify the alternate token cost or how an altered representation would affect future behavior.
