# Development renderer contract

Normal is the exact observation_template in the pinned upstream
`config/benchmarks/swebench.yaml`. It merges stdout/stderr, truncates at the
upstream 10,000-character threshold, and retains the same head, tail and warning.

Compact is a deterministic JSON encoding of that already rendered text's
fields. It preserves warning advice, return code, exception text, retained
output characters and elision count. Its inverse reconstructs Normal exactly.
Command identity remains in the unchanged provider call linkage and history.
No hidden raw field is added. Ambiguous framing falls back to a JSON string
containing the complete Normal text. That fallback may increase bytes; no
outcome-driven optimization is allowed. No stdout content is summarized.

The two parsers must agree, and inverse reconstruction must equal the Normal
text byte for byte for every dispatched output. A failure stops delivery and
is an infrastructure defect, never a task failure. A larger Compact encoding
is not itself a defect or reason to change treatment.
