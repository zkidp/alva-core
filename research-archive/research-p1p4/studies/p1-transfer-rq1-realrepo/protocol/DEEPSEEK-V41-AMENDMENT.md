# DeepSeek-V4.1 provider amendment

This amendment supersedes the original generic second-model rule for ALVA-P1-TRANSFER.

## Provider binding

- Model A: OpenAI `gpt-5.6-luna`, Responses API.
- Model B: DeepSeek `deepseek-flash`, resolved at setup to DeepSeek-V4.1-Flash.
- DeepSeek base URL: `https://api.deepseek.com`.
- DeepSeek credential environment variable: `DEEPSEEK_API_KEY`.
- Legacy aliases are prohibited as formal model identities.

## Reasoning and tool-loop binding

DeepSeek thinking is explicitly enabled with high effort. The provider-specific adapter must not send unsupported OpenAI-only parameters. For tool-bearing multi-turn calls, the adapter must preserve the provider-returned reasoning content required by the DeepSeek protocol. Normal and Compact must use byte-equivalent provider/model/reasoning configuration within each model family; cross-family configuration differences are recorded as nuisance variables.

Before any formal population freeze, a non-scientific toy canary must validate authentication, request acceptance, function calls, multi-turn function-result continuation, usage fields, cache accounting when exposed, output limits, error handling, and JSON argument integrity. Canary responses and actual returned model metadata must be retained. No formal SWE-bench task may be used for this canary.

## Cost and claims

Provider-reported total tokens remain the primary economy endpoint, calculated separately for OpenAI and DeepSeek. Cross-model reporting is limited to task-level log-ratio descriptive synthesis. Provider prices and actual execution time may support descriptive dollar accounting but cannot replace token endpoints.

If both model families complete, claims remain bounded to the evaluated families. A consistent direction may be reported only as observed in both evaluated families; divergent results must be reported as model-dependent.

## Current gate result

An explicitly supplied DeepSeek credential was injected into process memory only. The first canary request exposed an unsupported forced `tool_choice` in thinking mode; the adapter removed that field. A second attempt completed the tool loop but exposed mutable-request archival corruption; immutable request bytes were then captured at dispatch. The final canary passed authentication, request acceptance, tool calling, multi-turn continuation, JSON argument integrity, usage accounting, cache accounting, and distinct raw request archival. The provider returned `deepseek-flash`. Across all attempts, five non-scientific DeepSeek provider calls occurred; no formal task was used and no scientific session started.
