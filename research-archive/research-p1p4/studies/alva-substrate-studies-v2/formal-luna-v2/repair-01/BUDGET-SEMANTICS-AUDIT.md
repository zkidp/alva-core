# Budget Semantics Audit

Status: `PASS`

The frozen model contract and every visible package set the session limits to 120,000 provider total tokens and 32,768 output tokens. The frozen implementation accumulates the provider's `usage.total_tokens` field. Across all 7,255 successful historical responses, that field equals `input_tokens + output_tokens`; there are zero mismatches. Cached tokens are a subset of input tokens and reasoning tokens are a subset of output tokens, so neither is added again.

Before a request, the implementation stops when an accumulated limit has been reached. Otherwise it sets `max_output_tokens` to `min(32,768, remaining output tokens, remaining provider total tokens)`. It does not prospectively estimate or subtract the next request's input tokens. No separate frozen definition requiring such prospective estimation was found. Repair 01 preserves this provider-reported, post-response accounting exactly and records the absence of prospective input estimation rather than silently introducing a new budget meaning.

The complete historical request-state audit found exactly one effective cap in 1–15: the known affected session before request 25, cap 3. No valid historical disposition changes, and no other historical fatal state exists.
