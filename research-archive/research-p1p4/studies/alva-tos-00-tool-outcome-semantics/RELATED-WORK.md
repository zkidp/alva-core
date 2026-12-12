# Related-work audit

The closest empirical overlap is [Feedback That Backfires](https://arxiv.org/abs/2608.23651), which varies failure/success/neutral feedback for the same failed tool call and measures subsequent behavior. It studies the behavioral consequence of labels, not a source-grounded L0–L4 taxonomy or revision-bound request satisfaction.

[Failure as a Process](https://arxiv.org/abs/2607.09510), [The Observability Gap](https://arxiv.org/abs/2603.26942), [What Breaks When LLMs Code?](https://arxiv.org/abs/2605.30777), [From Confident Closing to Silent Failure](https://arxiv.org/abs/2606.09863), and [Beyond Resolution Rates](https://arxiv.org/abs/2604.02547) motivate trajectory- and outcome-aware evaluation. They overlap with failure localization and premature completion, but do not replace this tool-result contract audit.

At the protocol layer, the [MCP tools specification](https://modelcontextprotocol.io/specification/2025-06-18/server/tools) and [MCP TypeScript SDK error guidance](https://github.com/modelcontextprotocol/typescript-sdk/blob/main/docs/servers/errors.md) distinguish protocol errors from tool-execution errors through `isError`. [Anthropic's tool-result guidance](https://platform.claude.com/docs/en/agents-and-tools/tool-use/handle-tool-calls) likewise defines delivery of tool results and error content. These are transport/invocation conventions; they do not standardize changed/already-satisfied/unresolved/partial/stale/task-complete semantics.

Result: meaningful overlap exists, especially on error-label effects and trajectory observability. No reviewed work or protocol was found that fully specifies the five-level taxonomy together with deterministic coding-tool fixtures. This is a bounded search result, not a claim that no such work exists.
