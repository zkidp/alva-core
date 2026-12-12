# Paper 1 integration recommendation

## Completed-transfer recommendation (supersedes the preflight recommendation)

Disposition: **TRANSFER_NOT_REPLICATED**. These are proposals for a later
author-approved manuscript revision, not edits to Paper 1. Primary sources:
REPORT.md, results/ANALYSIS.json, FINAL-VALIDATION.json, and
postclosure/ARITHMETIC-VALIDATION.json. The manuscript inspected was
`submission-saner2027-v2-p3-src/main.tex` at Paper 1 commit
`18b3df30f9d74cc99847d7a43d283bb4ac99205f`.

### Abstract — BOUNDED

If space permits, add after the existing findings:
“A separate prospective transfer study on 12 real-repository tasks did not
reproduce consistent full-session token economy from lossless observation
serialization alone across the two evaluated model families.”
Do not replace the original RQ1 result or imply a confirmatory replication.

### Introduction — SUPPORTED / BOUNDED

Add to the scope paragraph, not as a claimed new positive contribution:
“We additionally probe whether serialization-only interface compression
transfers to a conventional coding-agent workflow on real repositories. This
is a narrower intervention than the compact semantic-interface bundle in RQ1.”
The implemented distinction is SUPPORTED; extrapolation beyond the evaluated
population remains BOUNDED. Do not claim this isolates the cause of RQ1's gain.

### Methods — SUPPORTED

Add a separate Study 4 paragraph:
“The prospective transfer uses 12 prequalified SWE-bench Verified tasks from
four repositories, two models, two observation renderers and two repetitions
(96 scheduled slots). A pinned mini-SWE-agent loop and official SWE-bench
evaluator are shared. Normal uses the upstream observation template; Compact
is an exactly invertible deterministic serialization of that same rendered
observation, retaining truncation and task information. OpenAI gpt-5.6-luna
and DeepSeek deepseek-flash use fixed within-model configurations. Token
ratios sum repetitions within task/model/arm before task-level geometric
aggregation; provider token units are not pooled.”

Disclose the Linux/NAS backend, exact pins and resource limits via artifact
reference. Report DeepSeek-V4.1-Flash as the setup family, with the returned
identity limited to `deepseek-flash`. Say “two model families from two
independent providers,” not “generalizes across models.”

### New real-repository transfer section — SUPPORTED

Place after the existing three RQ results and before cross-study interpretation.
Include the task table from REPORT.md (all 12, including nulls), the two-row
model table, and the 47 complete pair transitions. Explicitly state:
“All 96 scheduled slots closed: 95 completed sessions and one pre-provider
image-download failure. The infrastructure-invalid Normal/DeepSeek slot was
not rerun or imputed; its affected task/model ratio and full-population
intervals remain unavailable.”

### Results — BOUNDED

Suggested text:
“Compact/Normal task-geometric total-token ratios were 0.9855 for Luna
(12 complete task pairs) and 1.0340 for DeepSeek (11). Correctness was
19/24 versus 19/24 for Luna and 12/23 versus 12/24 for DeepSeek; the latter
raw proportions have unequal denominators. Among 47 complete session pairs,
Compact alone resolved three and Normal alone resolved four. The results
do not support consistent serialization-only token economy across both
evaluated families.”

The full-population correctness estimate must not be replaced by a pooled
31/47 versus 31/48 comparison. Luna's exploratory log-ratio interval crosses
zero; the missing-data intervals stay null. No noninferiority or significance
claim is supported.

### Cross-study interpretation — BOUNDED

“The real-repository transfer did not reproduce the large RQ1 economy signal
with lossless serialization alone. This narrows, rather than overturns, the
interpretation of RQ1, whose compact interface also changed operation
granularity. The experiments do not identify which bundle component produced
the original effect.”

Do not relabel this study as a semantic substrate test. Keep RQ1's final HOLD
and its instrumentation-process self-assessment exactly intact.

### Threats — SUPPORTED

Add the small, qualification-conditioned 12-task population, two repetitions,
provider/model-specific token units and configuration, one incomplete pair,
61 TOKEN_CAP terminations, and observation-only treatment scope. State that
budget admission does not reserve next-input tokens. The outside-repository
metric is final Docker changed paths, including cache/temp trees, not a
complete security/write-event measure; regression details were unavailable
for empty-patch sessions. The 95 evaluated outcomes do not justify broad
model, repository or language generalization.

### Conclusion — BOUNDED

“A real-repository, two-provider transfer did not establish consistent economy
from lossless serialization alone, reinforcing that interface-economy claims
must specify the exact interaction bundle and execution budget.”

### Explicitly NOT SUPPORTED

- RQ1 HOLD becomes PASS because Study 4 ran.
- Compact observations universally save tokens, preserve correctness, or improve safety.
- Results generalize across coding agents, repositories, providers or languages.
- Serialization is proven ineffective, equivalent, or the cause of RQ1's result.
- 96 generated sessions, 48 complete pairs, or 12 complete DeepSeek token pairs.
- Zero observed regressions proves no unsafe behavior or no outside writes.
- A new causal explanation from the task/repository heterogeneity.

Keep the transfer as a clearly bounded external-validity result or appendix
according to venue space; do not automatically alter the submission or launch
another experiment to pursue a positive outcome.

## Preserved preflight recommendation (historical, no longer current)

No Paper 1 integration is supported because the transfer study did not pass preflight and produced no scientific observations.

Do not add a Study 4 section, transfer-effect claim, task result, token ratio, or safety conclusion. Historical RQ1 remains `HOLD`; this preflight has no bearing on that disposition. Both provider canaries pass. The Linux/NAS amendment now supersedes Modal and the fixed 120 GB gate. A future resumed study requires authenticated NAS mounting, storage/write validation, and successful qualification on the exact fixed Linux backend under the frozen low-disk cache/cleanup policy.
