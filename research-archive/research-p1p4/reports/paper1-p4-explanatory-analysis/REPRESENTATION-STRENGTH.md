# Representation strength: post-hoc descriptive census

All 96 frozen slot manifests were verified, including invalid slot 013. The 95 scientific trajectories contain 1,863 archived rendered observations: 660 OpenAI and 1,203 DeepSeek. Every raw observation was passed through the exact frozen Normal renderer and its Compact inverse-preserving adapter. All 1,863 actual-arm matches and inverse checks pass; no opaque fallback occurred. Normal's existing head/tail truncation occurred in 130 observations and was preserved, not undone.

| Quantity | Normal | Compact | Compact / Normal |
|---|---:|---:|---:|
| Generated observation UTF-8 bytes, once per event | 5,001,041 | 5,203,128 | 1.040409 |
| Bytes repeated at actual subsequent request positions | 47,160,110 | 48,724,336 | 1.033168 |

Compact is shorter for 3 events, equal for 0, and longer for 1,860. The median event ratio is 1.029781 (IQR 1.022517–1.040403). Session-equal mean ratio is 1.041365; median is 1.029616. Every session's generated-byte ratio exceeds one. Ratios of byte sums are 1.042437 for OpenAI observations and 1.038427 for DeepSeek observations. Full distributions and repository/arm summaries are in the JSON, not selectively filtered by outcome or observed arm.

## Produced is not necessarily delivered

Observation identity is joined to function-call output by call ID within its session. Exact string equality is required at every occurrence. There are 14,808 actual delivery occurrences; 72 observations never enter a later generation request. The repeated-byte calculation retains the realized request positions of each trajectory and changes only the local representation being measured. It is not an alternate trajectory and does not estimate what the other arm would have generated or spent.

## Meaning and limits

The name Compact is a treatment label, not an achieved compression guarantee. JSON keys, quoting, escaping and newlines can outweigh removal of XML-like wrappers. Information equivalence passed; representation-strength reduction in bytes did not. This is a negative manipulation-strength observation rather than a rescue of the transfer result.

`TOKEN_EFFECT_NOT_IDENTIFIED`: the frozen evidence does not establish exact local tokenizer identity/version for either provider. UTF-8 bytes and Unicode characters are measured separately. No byte-to-token conversion or generic tokenizer proxy is labeled exact. Actual provider usage belongs to actual requests only. Cached input is not subtracted. No provider/input-count calls occurred. A full-request counterfactual token effect and causal mediation are not claimed.

## Full-request wire-byte context

The optional local fixed-history check replaces only observation string values, retaining task, actions, schemas, reasoning fields and order. All 1,455 re-serialized actual-arm payloads byte-match their frozen requests. These are transport JSON byte lengths, including escaped strings, not model-visible tokenizer units. The combined hypothetical Normal/Compact wire sizes at the fixed histories are 84,908,820 / 86,752,769 bytes. Actual observation string values occupy 55.46% of OpenAI and 60.72% of DeepSeek request-wire bytes. Those shares include JSON quotes/escapes but exclude enclosing field keys; they are not percentages of provider input tokens. Full per-request figures are in FIXED-HISTORY-REQUEST-BYTES.json. No hypothetical provider accounting is assigned.

Reproduction: `python analyze.py --raw <private extracted 96-slot root> --mini <pinned mini-swe-agent repository>`. Required local packages: PyYAML and Jinja2. The script imports only the frozen renderer, never the provider runtime. Raw archive content is not copied into this package.
