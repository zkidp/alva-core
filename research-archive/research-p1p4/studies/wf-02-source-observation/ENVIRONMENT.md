# Actual preparation environment and calibration

- Core worktree branch: `codex/wf-02-source-observation`, starting from
  `49baab047cc749b3650404fcebc24f2724e3278e`.
- Research branch: `codex/wf-02-comparison-preparation`, starting from
  `94777dcc4f3077f6f07fe853ce0889325c16f5c2`.
- Both remote starting refs matched these commits when fetched. No branch merges.
- Local WSL Ubuntu on the same WF-01 Linux environment, Linux
  `6.18.33.2-microsoft-standard-WSL2`; Python 3.12.3; rustc 1.89.0
  `(29483883e 2025-08-04)`; Cargo 1.89.0. This is not a run on the LAN server.
- CLI `/root/wf01-target/debug/alva`, `alva 0.14.1-preview.2`, SHA256
  `4d0420313f7018e7b1784e4b0de47b6053bf1694045ea34d78f49183e7295c56`.
  Compiler source is unchanged from WF-01 (ed52e448 platform). No rebuild,
  compiler change, installed plugin or MCP platform update was required.
- `alva doctor`: compiler, Rust, Cargo OK; optional WASM target absent.
- Entry: `python3 scripts/source_workbench.py`, real stdin/stdout JSONL.
  T+V uses a fresh actual `alva agent` process per view, with begin/view/abort in
  one process. The wrapper disallows commit and mutation; it does not merely
  instruct an unrestricted agent not to mutate.

## Observed verification

`ALVA_BIN=/root/wf01-target/debug/alva python3 tests/runtime/source_workbench_test.py -v`
passed 8/8 on the live binary (7.459 seconds for the recorded run):
source/AIR and path isolation, T/readonly mutation denial, concurrent-change
refusal, identical T/T+V edit bytes, post-edit freshness/stale rejection,
common read behavior and broken-manifest repair, real JSONL check/view/build/
WF-01 acceptance, and external-module/symlink denial.

The live JSONL calibration performs native build + generated tests and invokes
WF-01 config_cases through the actual `test` endpoint: 11 groups PASS (the
optional legacy-binary group is not requested here; WF-01 separately passed it).
Source bytes/revision were unchanged by observation, check, build and tests.
The calibration's temporary edit was for freshness checking only and is not
included in any future task population or counted as task completion.

New task acceptance on the WF-01 binary has expected negative results:

- W02-1: missing dependency incorrectly accepted by baseline.
- W02-2: baseline builds/reports all five packages, not the requested closure.
- W02-3: baseline ignores dry-run and reaches the promotion failpoint (exit 17).

These are feature-absence checks, not T/T+V outcomes. An initial shell loop
lost its task variable at the PowerShell/WSL quoting boundary and invoked the
parser with an empty task; it was replaced with explicit PowerShell arguments.
Those invocation errors are not counted as baseline behavior tests.

Current Codex wrote/debugged this preparation. Independent model/API calls = 0;
this does NOT mean zero-model development. No task solutions, arm outcome
comparisons, pilots or formal studies were run. No claim of reduced tokens or
superiority follows from these tool tests.

## Execution-preparation continuation (before first comparison request)

Core workbench committed/pushed as `ddd9b2efc322e8c902e985605c98878d2b1cf350`,
parent WF-01. Added common read pagination so long source files are accessible.
Final core binding is `368d6477222cc11f0870295f7e2175241b9d9a01`, a small
pre-request follow-up retaining returncode/ok when diagnostic text is truncated.
Actual executable/compiler hash unchanged. Added bubblewrap 0.9.0 for generated
code isolation; initially cc was unavailable because /etc/alternatives was not
mounted. Readonly alternatives binding repaired this before any comparison.
Sandbox preflight now passes: non-provisioned file inaccessible, all three task
baseline failures preserved, and B1–B11/C1–C11 PASS inside the same sandbox.
No full successful solutions for the three tasks were created or claimed.

WF-01 mapping: current groups C1 through C11 are exactly those in config_cases.py
(default; closure; node isolation; exact bytes; pre-promote crash; post-promote
reversion; new-config recovery; state compatibility; live deps; corrupt/missing
output; config read errors). C12 (a separately supplied historical binary's real
state upgrade) is NOT run here; C8 still tests legacy/unknown/incomplete metadata.
The original WF-01 run separately passed C12, which is not recounted here.

Acceptance basic tests cover normal parsing, wrong result, missing executable,
missing expected artifact, compile failure, infrastructure timeout and parser
fault, plus provider usage consistency/no double counting. They are synthetic
branch checks, not proof of all task-success paths.

No generation request is sent by model availability checking: an authenticated
GET /v1/models/gpt-5.6-luna returned HTTP 200. Actual comparison API usage is
counted separately from the first POST in the committed 12-position execution.
