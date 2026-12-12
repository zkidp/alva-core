# E4 layer 2 — termination

## By arm

| arm | MODEL_FINAL | MAX_TOOL_STEPS |
|---|---:|---:|
| TEXT | 23 | 1 |
| TEXT_VERIFY | 21 | 3 |
| HYBRID | 22 | 2 |
| FULL_ALVA | 18 | 6 |
| total | 84 | 12 |

Correction to the pre-analysis estimate: the mechanically derived split is
**FULL_ALVA 6 / TEXT_VERIFY 3 / HYBRID 2 / TEXT 1** (not 5/4/2/1).

## MODEL_FINAL vs MAX_TOOL_STEPS x verifier

```text
MODEL_FINAL   84 = 54 PASS + 30 FAIL
MAX_TOOL_STEPS 12 = 0 PASS + 12 FAIL (all recorded as formal observations)
```

## MAX_TOOL_STEPS cells (12)

```text
A02-TEXT_VERIFY-r1   A03-FULL_ALVA-r1   A03-FULL_ALVA-r2
A03-HYBRID-r1        A04-HYBRID-r1      A07-TEXT-r2
A07-TEXT_VERIFY-r1   A07-TEXT_VERIFY-r2 A08-FULL_ALVA-r2
A10-FULL_ALVA-r1     A11-FULL_ALVA-r1   A11-FULL_ALVA-r2
```

By task: A02 1 · A03 3 · A04 1 · A07 3 · A08 1 · A10 1 · A11 2.

The structured arms hit the 32-step cap more often (FULL 6, TV 3, HYBRID 2
vs TEXT 1). This is a descriptive asymmetry; no causal interpretation is
claimed in this layer.
