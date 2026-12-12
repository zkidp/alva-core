# VNext-03B: recovery workflow attribution

Zero-new-model-call configuration audit, cost reconciliation, and complete OLD
trajectory replay. This is a developmental diagnostic, not new confirmatory
evidence and not a change to the closed V2 or VNext-03 results.

Read [the findings](analysis/FINDINGS.md), [scope and method](protocol.md),
[machine-readable results](derived/ATTRIBUTION.json), and
[validation](derived/VALIDATION.json).

Reproduce from the repository root with Python 3.14 and the pinned OLD binary:

```powershell
python studies/vnext-03b-recovery-workflow-attribution/analysis/analyze.py <OLD-alva.exe>
```

The original ignored VNext-03 `private-run` evidence must be available locally.
The script checks every raw response hash, reconciles each operative group's
usage, replays all 54 OLD groups in isolated temporary projects, and requires
exact final tree hashes and verifier results. It neither creates a provider nor
reads credentials. Raw responses, assignments, source patch bodies, and hidden
oracle content are not copied into this study's public outputs. Source hashes
include private evidence references for local reproducibility, not their contents.

02A remains foundational; 02B remains optional. No core API/default changes,
batch patch, new tasks, or model experiments are included.
