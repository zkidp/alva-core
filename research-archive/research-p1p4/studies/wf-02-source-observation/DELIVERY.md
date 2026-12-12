# WF-02 delivery index

Preparation and the bounded 12-run development comparison are complete. No new
maintenance feature implementation resulted from these runs. See
[WORKFLOW-READOUT.md](WORKFLOW-READOUT.md) for interpretation and
[results/RESULTS.md](results/RESULTS.md) for the task/repeat table.

## Git identities

- Core branch: `codex/wf-02-source-observation`
- Core HEAD: `368d6477222cc11f0870295f7e2175241b9d9a01`
- Core parent: `ddd9b2efc322e8c902e985605c98878d2b1cf350`
- Core WF-01 ancestor: `49baab047cc749b3650404fcebc24f2724e3278e`
- Research branch: `codex/wf-02-comparison-preparation`
- Research preparation HEAD / result-commit parent:
  `a5fd75524b5a89293fe699f5b687c1f75bad6f5e`
- Research WF-01 ancestor: `94777dcc4f3077f6f07fe853ce0889325c16f5c2`

The result commit adds only the six files listed below; its immutable Git
identity is the commit containing this file, reported separately on delivery
to avoid a self-referencing hash. All preparation artifacts are unchanged.

## Exact changed files relative to the stated WF-01 ancestors

Core (three additions):

```text
docs/WF-02-SOURCE-WORKBENCH.md
scripts/source_workbench.py
tests/runtime/source_workbench_test.py
```

Research (20 additions, all below `studies/wf-02-source-observation/`):

```text
.gitignore
COMPARISON-PLAN.md
ENVIRONMENT.md
EXECUTION-CONFIG.json
INPUTS.json
PREPARATION-CHECKS.json
SYSTEM-PROMPT.txt
TASKS.md
acceptance.py
evaluation.py
preflight.py
run_comparison.py
sandbox.py
test_execution.py
DELIVERY.md
WORKFLOW-READOUT.md
analyze_execution.py
results/RAW-EVIDENCE-MANIFEST.json
results/RESULTS.json
results/RESULTS.md
```

The first 14 are preparation commit contents; the final six are additive
post-execution analysis/delivery records. Compiler/application code, Private,
papers and historical evidence have no WF-02 changes.

## Evidence delivery and verification

Private raw archive, outside Git:
`WF-02-EXECUTION-01.tar.gz`, 3,770,896 bytes, 1,130 exact file entries.
SHA256: `90ea3017ba91676a252756bd3347e1530e1b1e59cc1071a69330fcafdedbe4a6`.
Contains original request/response/tool records, identities, final sources,
trusted tests, final verification outputs and summaries. Credentials and
regenerable build/cache directories are not included. Raw files were not
replaced by reconstructed trajectories.

Offline validator: PASS, no reconciliation errors; all archive entries verified.
Final acceptance/accounting branch unit tests: 8/8 PASS. Runtime preparation
tests: 8/8 PASS. Final builds and B1–B11/C1–C11: 12/12 PASS per suite;
new tasks: 0/12 PASS. Optional historical-binary C12 was not executed here.

Actual independent API usage: 222 requests, 1,892,714 total tokens
(1,874,340 input, including 1,669,784 cached; 18,374 output).
No additional independent model requests are authorized or pending.
