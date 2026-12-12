# E4R — post-hoc corrective replication execution freeze

> Date: 2026-08-29 · Status: **E4R_READY (blind review pending)**
> Basis: `TASK-CONCORDANCE-REPAIR-01.md` (statement authoritative;
> only fixture/checkspec/reference repaired). Qualification: 4/4 repaired
> tasks pass TASK-CONCORDANCE-GATE-01 (reference PASS, wrong variants
> FAIL, fixture compiles).

## 1. Pins

```text
alva-core branch            : codex/e4-interface-architecture-luna
runner commit               : 8c9c1dd50fc82c16a99c313343c79fb12f6dabcd
formal_luna_runner.py SHA   : A7726D34053ECCE8C177DF05647E7BCD802FD85152357688C1652A08C91448F1
binary SHA-256              : eeb8d437c262fbfe1502141d26150fbfdecf15699eb521a4469b90ec7b8cca23
model / protocol            : gpt-5.6-luna / openai-responses-function-loop-v1
reasoning / max_output      : high / 16384
max_tool_steps              : 32
arm schemas                 : frozen TOOLS-{TEXT,TEXT_VERIFY,HYBRID,FULL_ALVA}.json
```

## 2. Frozen artifacts

| artifact | SHA-256 |
|---|---|
| `TASK-CONCORDANCE-REPAIR-01.md` | `4A504EB1CDF2C0304742CCF1C9C58FECC4C21ED5E2B5CBB0AD3EF75C94B5181B` |
| `TASK-STATEMENTS-E4R.json` | `FDDDA3FA901918D09B38CEA565AE164735F6763E9B96E2C3A877E50CCAD67626` |
| `QUALIFICATION-RECORD-E4R.json` | `BA4F4826F995E95B3D67B2417C3190B3CA4597967E4E29B69CD4545719DF4A30` |

Repaired task input hashes (as uploaded to the server):

| task | fixture tree | checkspec | metadata |
|---|---|---|---|
| A03 | `84789E57…C307BB` | `AE58F5EF…602CF` | `AB78C627…B2647` |
| A06 | `E8F3DC69…812DB` | `F7BC5E21…B59FD` | `5855B06B…6634A` |
| A08 | `6B7DAC7F…82CD1` | `714BC3C7…AF6CD` | `86DA9DEA…821D1` |
| A11 | `86170174…661774` | `6E6918D6…3CD52` | `1E19C9DF…64160` |

## 3. Schedule

```text
4 repaired tasks (A03, A06, A08, A11) x 4 arms x 2 reps = 32 cells
order: task-major, arm order TEXT/TEXT_VERIFY/HYBRID/FULL_ALVA, reps 1,2
```

## 4. Launch (server)

```bash
cd $HOME/e4-interface-architecture/alva-core/tests/e4/runner
OPENAI_API_KEY=<env-only> nohup python3 formal_luna_runner.py \
  --tasks $HOME/e4-interface-architecture/task-inputs-e4r/tasks/authoring \
  --alva $HOME/e4-interface-architecture/alva-e4-linux \
  --statements $HOME/e4-interface-architecture/task-inputs-e4r/TASK-STATEMENTS-E4R.json \
  --prompt-registry $HOME/e4-interface-architecture/formal/PROMPT-REGISTRY.json \
  --out $HOME/e4-interface-architecture/formal/e4r-run-01 \
  > $HOME/e4-interface-architecture/formal/e4r-run-01/run.log 2>&1 &
```

Key is environment-only (SSH stdin injection); same as E4.

## 5. Identity and reporting rules

```text
label       : post-hoc corrective replication / repaired-task follow-up
original E4 : unchanged, never merged, never re-scored (54/42 stands)
corrected view : 8 non-defective tasks (64 runs) + E4R (32 runs) = 96-run
              composite, explicitly post-hoc corrected dataset
```

## 6. Not changed

```text
statement text              : unchanged
compiler / core capability  : unchanged
preregistered gates/metrics : unchanged
```
