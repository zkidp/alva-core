# Paper 1 — Citation Map

**Record:** `E5_P9_CITATION_MAP_01`. External citations below are exactly the 17 verified records of `P8-RELATED-WORK-MATRIX.csv` / `P8-CITATION-VERIFICATION.json` (all VERIFIED by web retrieval; identifiers included). Internal references are frozen repo artifacts. No citation is included on title-only inference.

## External citations

| ID | Work | Identifier | Used in draft section(s) | Purpose |
| --- | --- | --- | --- | --- |
| W01 | Chen et al. — Evaluating Large Language Models Trained on Code (2021) | arXiv:2107.03374 | 2.1 | Functional-correctness evaluation precedent (task-side validity) |
| W02 | Jimenez et al. — SWE-bench (ICLR 2024) | arXiv:2310.06770 | 2.1 | Execution-environment/task validity in real repos |
| W03 | Sainz et al. — NLP Evaluation in trouble (EMNLP 2023 Findings) | arXiv:2310.18018 | 2.1 | Benchmark contamination as validity threat |
| W04 | Xu et al. — Benchmark Data Contamination survey (2024) | arXiv:2406.04244 | 2.1 | Contamination taxonomy/mitigations |
| W05 | Schick et al. — Toolformer (2023) | arXiv:2302.04761 | 2.2 | Tool-use learning; call decisions |
| W06 | Patil et al. — Gorilla (2023) | arXiv:2305.15334 | 2.2 | API-call accuracy benchmarks |
| W07 | Qin et al. — ToolLLM (ICLR 2024) | arXiv:2307.16789 | 2.2 | Executable tool-use evaluation at scale |
| W08 | Chen et al. — T-Eval (ACL 2024) | arXiv:2312.14033 | 2.2 | Stepwise decomposition of tool capability |
| W09 | Wang et al. — MINT (ICLR 2024) | arXiv:2309.10691 | 2.2 | Multi-turn tool interaction evaluation |
| W10 | Yao et al. — τ-bench (ICLR 2025) | arXiv:2406.12045 | 2.2 | Trajectory reliability (pass^k) |
| W11 | Yao et al. — ReAct (ICLR 2023) | arXiv:2210.03629 | 2.3 | Reasoning/acting interface paradigm |
| W12 | Liu et al. — AgentBench (ICLR 2024) | arXiv:2308.03688 | 2.3 | Multi-environment agent benchmarks; environment variance |
| W13 | Kapoor et al. — AI Agents That Matter (2024) | arXiv:2407.01502 | 2.3 | Evaluation-practice critique (cost, holdouts, standardization) |
| W14 | Vats — The Scaffold Effect (2026, artifact) | DOI:10.5281/zenodo.19819492; github.com/namanvats/scaffold-effects | 2.3 | Harness-driven cost variance |
| W15 | Borrelli — treatment fidelity in public health trials (2011) | DOI:10.1111/j.1752-7325.2011.00233.x | 2.4 | Conceptual antecedent: fidelity dimensions |
| W16 | Gresham — Evolution of the Treatment Integrity Concept (2009) | ERIC EJ867979 (School Psychology Review 38(4):533–540) | 2.4 | Treatment integrity tradition |
| W17 | Qin et al. — Tool Learning with Foundation Models survey (2023) | arXiv:2304.08354 | 2.2, 2.3 | Tool-learning landscape (interface/execution/evaluation) |

## Internal (frozen artifact) references used by the draft

| Reference | Path in canonical repo (branch `codex/e5-preselection-mixed-package-correction-02`) | Draft use |
| --- | --- | --- |
| E5 formal experiment report | `reports/e5/E5-FORMAL-EXPERIMENT-REPORT.md` | Design, confirmatory results, integrity, tables |
| Final result index | `/srv/alva/evidence/e5-formal/E5-FORMAL-RESULT-INDEX.json` (SHA-256 `8d65809d…`) | All session/task outcome numbers |
| P0 rename efficiency | `reports/e5/measurement-wave/P0-RENAME-EFFICIENCY-RESULT.json/.md` | 14.4%, paired medians |
| P1 verifier fallback census | `reports/e5/measurement-wave/P1-VERIFIER-FALLBACK-CENSUS.*` | Verifier quality caveats |
| P2/P3 obligation protocol/analysis | `reports/e5/measurement-wave/P2-OBLIGATION-LEVEL-PROTOCOL.md`, `P3-OBLIGATION-LEVEL-*` | Obligation deltas, Ψ, OBL-002 bottleneck |
| P4 fidelity protocol | `reports/e5/measurement-wave/P4-TOOL-TREATMENT-FIDELITY-PROTOCOL.md` | Five-layer framework |
| P5 causal-chain synthesis | `reports/e5/measurement-wave/P5-CAUSAL-CHAIN-*` | Treatment-state table |
| C0 migrate fidelity | `reports/e5/mechanism-c/MIGRATE-TREATMENT-FIDELITY.*` | 60/60 canonical rejection |
| C1 set_effect construct verdict | `reports/e5/mechanism-c/SET-EFFECT-CONSTRUCT-VERDICT.json` | C001 defect; C028–C051 valid hard tasks |
| C3 static moderator analysis | `reports/e5/mechanism-c/E5-STATIC-MODERATOR-ANALYSIS.md` | Radius moderation unsupported |
| C4.3/C4.4 focused checks | `reports/e5/mechanism-c/RENAME-PAIRED-EFFICIENCY.*`, `TV32-MATCHED-COMPARISON.*` | Paired efficiency, TV32 |
| D0 reconciliation/sensitivity | `reports/e5/mechanism-c/E5-D0-RECONCILIATION.md`, `E5-D0-C001-SENSITIVITY.json` | Wording boundary; 119-task sensitivity |
| P6 paper freeze | `reports/e5/paper-design/PAPER-STRUCTURE-V2.md` etc. | Structure, claim hierarchy, figure spec |
| P7 design/power/decision | `reports/e5/paper-design/P7-*` | Future-work framing; decision B |
| P8 audit | `reports/e5/paper-design/P8-*` | Novelty boundary, related-work draft |

## Formatting rules

- Titles: cite arXiv titles as published; the Scaffold Effect is cited as preprint/artifact (GitHub + Zenodo DOI) because that is the verified object matching the cited title.
- No URL-only citations for claims; identifiers are always included.
- If a venue assertion is challenged, it can be reduced to "arXiv preprint" for W05, W06, W13, W17 (and W01, W04) without changing any scientific claim.
