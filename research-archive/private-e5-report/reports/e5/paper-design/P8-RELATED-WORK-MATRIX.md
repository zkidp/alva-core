# P8 — Related-Work Matrix

Categories: 1 = task-side validity; 2 = model-side tool reliability; 3 = harness/interface effects; 4 = experimenter-side treatment fidelity.

## TASK-SIDE VALIDITY

| ID | Work | Identifier | Establishes | Does not establish |
| --- | --- | --- | --- | --- |
| W01 | Evaluating Large Language Models Trained on Code (Chen, M., Tworek, J., Jun, H., et al., 2021, arXiv) | arXiv:2107.03374 | HumanEval-style functional correctness as a code benchmark; problem-level pass@k. | Does not validate that benchmark tasks are solvable by the intended mechanism or free of execution-environment artifacts beyond unit tests. |
| W02 | SWE-bench: Can Language Models Resolve Real-World GitHub Issues? (Jimenez, C. E., Yang, J., Wettig, A., Yao, S., Pei, K., Press, O., Narasimhan, K., 2024, ICLR 2024) | arXiv:2310.06770 | Real-repo task collection with execution environments; notes that environment/test-command validity is a construction concern. | Does not mechanically validate the treatment tool itself (models use arbitrary edit interfaces); no fail-closed executor gate. |
| W03 | NLP Evaluation in trouble: On the Need to Measure LLM Data Contamination for each Benchmark (Sainz, O., Campos, J. A., Garcia-Ferrero, I., et al., 2023, EMNLP 2023 Findings) | arXiv:2310.18018 | Contamination is a benchmark-validity threat needing per-benchmark measurement. | Does not address whether the experimental treatment was mechanically delivered. |
| W04 | Benchmark Data Contamination of Large Language Models: A Survey (Xu, C., Guan, S., Greene, D., Kechadi, M.-T., 2024, arXiv) | arXiv:2406.04244 | Taxonomy and mitigation landscape for benchmark contamination. | Does not treat tool/treatment delivery as part of evaluation validity. |

## MODEL-SIDE TOOL RELIABILITY

| ID | Work | Identifier | Establishes | Does not establish |
| --- | --- | --- | --- | --- |
| W05 | Toolformer: Language Models Can Teach Themselves to Use Tools (Schick, T., Dwivedi-Yu, J., Dessi, R., et al., 2023, arXiv) | arXiv:2302.04761 | Self-supervised tool-call learning; decisions about which API to call matter. | Does not verify that the executor performs intended semantics or that invalid calls fail closed. |
| W06 | Gorilla: Large Language Model Connected with Massive APIs (Patil, S. G., Zhang, T., Wang, X., Gonzalez, J. E., 2023, arXiv) | arXiv:2305.15334 | API-call accuracy benchmark; retrieval-aware call generation. | Does not validate executor effects of calls (state transition, propagation, preservation). |
| W07 | ToolLLM: Facilitating Large Language Models to Master 16000+ Real-world APIs (Qin, Y., Liang, S., Ye, Y., et al., 2024, ICLR 2024) | arXiv:2307.16789 | ToolBench/APIBench-style evaluation of tool use with executable backends. | Execution scoring is backend-level; no experimenter-side mechanical fidelity audit of a single semantic tool. |
| W08 | T-Eval: Evaluating the Tool Utilization Capability of Large Language Models Step by Step (Chen, Z., Du, W., Zhang, W., et al., 2024, ACL 2024 (Long Papers)) | arXiv:2312.14033 | Stepwise decomposition of tool-utilization capability and evaluation. | Stepwise evaluation targets model capability, not executor treatment validity. |
| W09 | MINT: Evaluating LLMs in Multi-turn Interaction with Tools and Language Feedback (Wang, X., Wang, Z., Liu, J., Chen, Y., Yuan, L., Peng, H., Ji, H., 2024, ICLR 2024) | arXiv:2309.10691 | Multi-turn evaluation harness where tools execute Python; per-turn feedback improves performance. | No canonical-invocation fidelity gate for the tools used; tool success treated as environment. |
| W10 | tau-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains (Yao, S., Shinn, N., Razavi, P., Narasimhan, K., 2025, ICLR 2025) | arXiv:2406.12045 | pass^k reliability metric; state-based faithful evaluation; tool agents inconsistent. | Evaluates agent reliability, not executor fidelity of a designed semantic tool. |

## HARNESS / INTERFACE EFFECTS

| ID | Work | Identifier | Establishes | Does not establish |
| --- | --- | --- | --- | --- |
| W11 | ReAct: Synergizing Reasoning and Acting in Language Models (Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., Cao, Y., 2023, ICLR 2023) | arXiv:2210.03629 | Reasoning/acting interface paradigm; environment feedback loop. | Interface comparisons confound prompt, tool surface, and executor; no treatment-fidelity audit. |
| W12 | AgentBench: Evaluating LLMs as Agents (Liu, X., Yu, H., Zhang, H., et al., 2024, ICLR 2024) | arXiv:2308.03688 | Multi-environment agent benchmark; environment differences are evaluation variance. | Does not attribute environment/harness differences to a validated treatment mechanism. |
| W13 | AI Agents That Matter (Kapoor, S., et al. (4 other authors), 2024, arXiv) | arXiv:2407.01502 | Agent evaluations need cost reporting, holdouts, and standardization; narrow accuracy focus is misleading. | Does not prescribe executor-level treatment validation or obligation-level scoring. |
| W14 | The Scaffold Effect: Agent Harnesses Introduce Larger Cost Variance Than Model Upgrades in Terminal Benchmark Evaluation (Vats, N., 2026, Preprint/artifact (GitHub)) | DOI:10.5281/zenodo.19819492; github.com/namanvats/scaffold-effects | Harness-level differences can dominate model-level differences in agent evaluation. | Does not validate that harness-exposed semantic tools deliver intended mutations. |

## EXPERIMENTER-SIDE TREATMENT FIDELITY

| ID | Work | Identifier | Establishes | Does not establish |
| --- | --- | --- | --- | --- |
| W15 | The assessment, monitoring, and enhancement of treatment fidelity in public health clinical trials (Borrelli, B., 2011, Journal of Public Health Dentistry) | DOI:10.1111/j.1752-7325.2011.00233.x | Treatment fidelity (design, training, delivery, receipt, enactment) is a distinct methodological construct in intervention trials. | Not instantiated for computational agent-tool experiments; no executable acceptance/fail-closed gates. |
| W16 | Evolution of the Treatment Integrity Concept: Current Status and Future Directions (Gresham, F. M., 2009, School Psychology Review 38(4)) | ERIC EJ867979 | Treatment integrity/procedural reliability tradition in behavioral intervention research. | Does not transfer to tool-executor fidelity or agent experiments. |
| W17 | Tool Learning with Foundation Models (Qin, Y., Hu, S., Lin, Y., et al., 2023, arXiv) | arXiv:2304.08354 | Survey framing of tool learning incl. interface design and evaluation practice. | Survey does not establish a mechanical treatment-fidelity protocol or report realized-treatment census. |
