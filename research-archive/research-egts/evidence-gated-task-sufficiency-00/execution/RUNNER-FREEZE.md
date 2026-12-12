# EVIDENCE-GATED-TASK-SUFFICIENCY-00A — RUNNER FREEZE (RESUME RUNNER)

```text
status        : NATURALISTIC_MODEL_EVALUATION_00A_RUNNER_FROZEN
authorization : NATURALISTIC_MODEL_EVALUATION_00A_RUNNER_FREEZE_AUTHORIZED
                (re-issued for the final-7 completion runner, 2026-08-26)
date          : 2026-08-26
branch        : codex/evidence-gated-task-sufficiency-00
scope         : RUNNER FREEZE ONLY — no model request is authorized by
                this record
```

## Current frozen identities (resume runner — current authority)

```text
runner_sha256:
  4886E92352827AE6A799A3ECA8F22AD5820052ACEBFECB131F0B4CEC6D39DBB7
  (committed bytes of execution/run_00a.py, mechanically recomputed at
   freeze; the runner file is NOT modified by this freeze)

pre_run_freeze_sha256:
  7D4F9976392CA931807263F926FB22329FF63FB0C0B8EDF33DD2578C5718EA51
  (committed bytes of
   NATURALISTIC-MODEL-EVALUATION-00A-PRE-RUN-FREEZE.md)

run_window:
  2026-08-24T22:15:00Z
  ..
  2026-09-05T23:59:59Z
  (START revised by NATURALISTIC_MODEL_EVALUATION_00A_RUN_WINDOW_PRE_EXECUTION_REVISION_AUTHORIZED;
   END unchanged)

planned_runs:
  3240
  (90 tasks x 3 models x 4 conditions x 3 runs)
```

## resume_source (recovery-source freeze binding)

```text
resume_source:
  partial_manifest_file: RUN-MANIFEST-COMPLETED-3233.json
  partial_manifest_sha256: 3ee4c06d624af580c92e0b3d18cfe18bdbcbdd7fafbdda68dc5ae049ffe103cb
  hold_record_file: HOLD-RECORD.json
  hold_record_sha256: ecf4b5057ad2936235b6d6e45d0591b4ee8ef93fec9b5adb2bb078af5399692e
  ds_precheck_sha256: b80aa5fd0b0a3ebf0c880e5dae5d33e0bc229c624625e4bf57dac6cb5ac38540
  completed_before_resume: 3233
  remaining_runs: 7
  next_run: W090__deepseek_v4_flash__C2__r2.json
```

Pins are LF-canonical SHA256 of the exact resume-source evidence. The
resume source is RUN-MANIFEST-COMPLETED-3233.json, mechanically rebuilt
from the 3233 completed bundle files after the uncontrolled termination
(first segment 2008 + resumed 1225); `--resume` fails closed unless the
local private files match these pins — resume is bound to the exact
3233-run completed evidence, and will run only the final 7 runs.

## External-pin mechanism (as reviewed and accepted)

```text
The runner contains NO self-SHA. This freeze record is the EXTERNAL pin:

  local run_00a.py bytes
    == git show HEAD:execution/run_00a.py
    == runner_sha256 in THIS record

G0 (--run/--resume) fails closed if this record is missing, the
authorization token is missing, or the pin does not match the committed
runner bytes.
```

## Verification status at freeze

```text
dry-run mechanically exercised:
  G0-G5
  3240-run plan

static/reviewer verified:
  G6-G13

resume integrity (local, no-network, at freeze):
  G14 resume_state on the real 3233-entry source ......... PASS
  G14 plan_remaining -> 7 (first = W090__deepseek_v4_flash__C2__r2)
  G14 resume-source frozen pins ......................... PASS

API/model request made:
  NONE

first model output:
  NONE
```

## First execution segment (HISTORICAL — not current authority)

```text
first_segment_runner_sha256 (historical):
  8B0DE9F3E371E1E9ABFF87E799AF76320F598184F61DA9F57B98BFACE77E7458

The first execution segment ran with the runner pinned at commit 8f9b1a9
(2008/3240 completed, 0 missing) and HOLDed at
W056__deepseek_v4_flash__C2__r1 with a deterministic 402
(HOLD-RECORD.json + RUN-MANIFEST-PARTIAL.json preserved). That runner
identity is historical; the current authority is the resume-capable
runner pinned above.
```

## Resume segment (HISTORICAL — not current authority)

```text
resume_segment_runner_sha256 (historical):
  098DE6A87280575B592E68ABBE073138743F53F78E1DD41571B430FBFE81C4BD

The first resume segment (1225 runs: W056 C2 r1 .. W090 deepseek C2 r1)
ran with the runner pinned at commit 1af8d69, completing 3233/3240 before
an uncontrolled termination (no controlled-HOLD artifacts were written;
cause not recoverable from the session). The final 7 runs
(W090 deepseek C2 r2 .. C4 r2) are completed by the current runner
pinned above, using resume source RUN-MANIFEST-COMPLETED-3233.json.
```

## Stage boundary after this freeze

```text
runner freeze         : COMPLETE / FROZEN (this record; final-7 completion runner)
final-7 execution     : AUTHORIZED by protocol-owner instruction
                        (2026-08-26: "只跑最后7个"; same resume mechanics)
first model output    : AUTHORIZED (only the 7 pinned runs; then STOP)
00A_EXECUTION_AUTHORIZED=1 : MAY BE SET for the final-7 resume run only
Dataset A/B           : PROHIBITED
```
