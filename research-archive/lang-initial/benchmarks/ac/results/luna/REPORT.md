# Luna second-model results (gpt-5.6-luna, formal 8x2x3 = 48)

Frozen identity per `FROZEN-LUNA.md`; harness: AEP 0.7, same tasks/prompts/verifiers as DeepSeek experiments; only the model/provider changed (reasoning=medium).

## 1. Integrity audit
- cells: 48/48; issues: none

## 2. Luna internal A vs C
| metric | A | C |
|---|---:|---:|
| verifier pass | 24/24 | 22/24 |
| wall median (s) | 50.9 | 95.5 |
| input median (M) | 0.16 | 0.36 |
| cached median (M) | 0.14 | 0.34 |
| uncached median (M) | 0.019 | 0.023 |
| output median (K) | 1.8 | 3.2 |
| first-check ok | 17/24 | 18/24 |
| fix median | 1.0 | 0.0 |
| protocol errors median | 0.0 | 3.5 |
| tool calls median | 13.5 | 27.0 |
- exact paired permutation (wall): p=0.0078
- exact paired permutation (tokens): p=0.0078

## 3. Per-task detail (Luna)
| task | A pass | A wall (s) | A tok (M) | C pass | C wall (s) | C tok (M) | C first | C perr | C tools |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| t01 | 3/3 | 60 | 0.20 | 3/3 | 117 | 0.41 | 1/3 | 4 | 29 |
| t02 | 3/3 | 55 | 0.19 | 3/3 | 116 | 0.43 | 0/3 | 5 | 31 |
| t03 | 3/3 | 51 | 0.18 | 3/3 | 66 | 0.27 | 3/3 | 2 | 21 |
| t04 | 3/3 | 45 | 0.12 | 3/3 | 92 | 0.34 | 2/3 | 3 | 28 |
| t05 | 3/3 | 43 | 0.14 | 3/3 | 91 | 0.28 | 3/3 | 3 | 27 |
| t06 | 3/3 | 42 | 0.12 | 2/3 | 73 | 0.27 | 3/3 | 2 | 23 |
| t07 | 3/3 | 67 | 0.24 | 2/3 | 484 | 1.58 | 3/3 | 20 | 60 |
| t08 | 3/3 | 46 | 0.13 | 3/3 | 139 | 0.45 | 3/3 | 6 | 29 |

## 4. Per-task C/A cost ratios
| task | wall C/A | tokens C/A |
|---|---:|---:|
| t01 | 1.94 | 2.07 |
| t02 | 2.11 | 2.25 |
| t03 | 1.29 | 1.44 |
| t04 | 2.02 | 2.82 |
| t05 | 2.10 | 2.00 |
| t06 | 1.74 | 2.19 |
| t07 | 7.27 | 6.46 |
| t08 | 3.04 | 3.50 |

## 5. Cross-model pattern comparison (Luna vs DeepSeek E2)
| task | wall C/A L | wall C/A D | tok C/A L | tok C/A D |
|---|---:|---:|---:|---:|
| t01 | 1.94 | 3.46 | 2.07 | 10.47 |
| t02 | 2.11 | 2.06 | 2.25 | 3.72 |
| t03 | 1.29 | 1.25 | 1.44 | 1.42 |
| t04 | 2.02 | 1.49 | 2.82 | 2.17 |
| t05 | 2.10 | 8.51 | 2.00 | 16.20 |
| t06 | 1.74 | 2.89 | 2.19 | 4.65 |
| t07 | 7.27 | 6.29 | 6.46 | 42.85 |
| t08 | 3.04 | 1.35 | 3.50 | 1.52 |

- wall-ratio ranking Luna: ['t03', 't06', 't01', 't04', 't05', 't02', 't08', 't07']
- wall-ratio ranking DeepSeek: ['t03', 't08', 't04', 't02', 't06', 't01', 't07', 't05']
- tasks with C/A wall ratio >3 in both: ['t07']
- t07 wall-ratio rank: Luna 8/8, DeepSeek 7/8
- mode-C pass: Luna 22/24 vs DeepSeek 24/24
- mode-C protocol-errors median: Luna 3.5 vs DeepSeek 7.5

## 6. Interpretation
The qualitative pattern replicates across model families: (1) structured editing is feasible and reaches near-ceiling correctness (Luna C 22/24, A 24/24; no significant A-vs-C difference); (2) mode C is more expensive than mode A on every task for both wall-clock and input tokens; (3) t07 is the largest structured-editing cost hotspot in both models (Luna 7.3x wall, DeepSeek 6.3x); (4) protocol errors are mode-C-only, and tool-call amplification is mode-C-only, in both models. Magnitudes differ: Luna's C/A token ratio is much smaller (2.3x overall vs DeepSeek's 4.4x) and its mode-C first-check pass rate is higher (18/24 vs DeepSeek's lower rates on the same protocol), consistent with Luna's faster, cheaper tier. Two Luna mode-C runs failed (t06, t07) where DeepSeek passed, showing the structured-editing cost is not model-invariant and that smaller models are more likely to fall short on the hardest restructuring tasks.
