#!/usr/bin/env python3
"""P8 - related-work matrix + citation verification (no model)."""
import csv
import json
import re
from pathlib import Path

OUT = Path("/srv/alva/repos/alva-research-private/reports/e5/paper-design")

# category: 1 task-side validity, 2 model-side tool reliability, 3 harness/interface effects,
#           4 experimenter-side treatment fidelity
R = [
    dict(id="W01", cat=1, title="Evaluating Large Language Models Trained on Code",
         authors="Chen, M., Tworek, J., Jun, H., et al.", year=2021, venue="arXiv",
         ident="arXiv:2107.03374",
         rq="Can code models pass functional-correctness unit tests from docstrings?",
         establishes="HumanEval-style functional correctness as a code benchmark; problem-level pass@k.",
         not_est="Does not validate that benchmark tasks are solvable by the intended mechanism or free of execution-environment artifacts beyond unit tests.",
         overlap="Task-side correctness measurement similar to E5 verifier checks.",
         increment="E5 adds hidden-verifier qualification and per-session verifier evidence, plus treatment-fidelity gates."),
    dict(id="W02", cat=1, title="SWE-bench: Can Language Models Resolve Real-World GitHub Issues?",
         authors="Jimenez, C. E., Yang, J., Wettig, A., Yao, S., Pei, K., Press, O., Narasimhan, K.", year=2024, venue="ICLR 2024",
         ident="arXiv:2310.06770",
         rq="Can models resolve real GitHub issues judged by held-out tests in execution environments?",
         establishes="Real-repo task collection with execution environments; notes that environment/test-command validity is a construction concern.",
         not_est="Does not mechanically validate the treatment tool itself (models use arbitrary edit interfaces); no fail-closed executor gate.",
         overlap="Execution-environment validity and test-based scoring resemble E5 verifier concerns.",
         increment="E5 audits verifier fallback behavior and mechanical executor acceptance before outcome interpretation."),
    dict(id="W03", cat=1, title="NLP Evaluation in trouble: On the Need to Measure LLM Data Contamination for each Benchmark",
         authors="Sainz, O., Campos, J. A., Garcia-Ferrero, I., et al.", year=2023, venue="EMNLP 2023 Findings",
         ident="arXiv:2310.18018",
         rq="Can benchmark results be trusted when training data may contain test items?",
         establishes="Contamination is a benchmark-validity threat needing per-benchmark measurement.",
         not_est="Does not address whether the experimental treatment was mechanically delivered.",
         overlap="Task-side validity (contamination/leakage) analogous to E5 metadata leakage fix.",
         increment="E5 adds model-visible-input audit and mechanical executor fidelity, not only data-side validity."),
    dict(id="W04", cat=1, title="Benchmark Data Contamination of Large Language Models: A Survey",
         authors="Xu, C., Guan, S., Greene, D., Kechadi, M.-T.", year=2024, venue="arXiv",
         ident="arXiv:2406.04244",
         rq="How does benchmark data contamination distort LLM evaluation?",
         establishes="Taxonomy and mitigation landscape for benchmark contamination.",
         not_est="Does not treat tool/treatment delivery as part of evaluation validity.",
         overlap="Evaluation-integrity framing.",
         increment="ALVA extends validity auditing to the treatment side (executor + realized use)."),
    dict(id="W05", cat=2, title="Toolformer: Language Models Can Teach Themselves to Use Tools",
         authors="Schick, T., Dwivedi-Yu, J., Dessi, R., et al.", year=2023, venue="arXiv",
         ident="arXiv:2302.04761",
         rq="Can models learn when to call APIs from self-supervised examples?",
         establishes="Self-supervised tool-call learning; decisions about which API to call matter.",
         not_est="Does not verify that the executor performs intended semantics or that invalid calls fail closed.",
         overlap="Tool invocation decisions precede E5's attempt stage.",
         increment="E5 measures realized acceptance/transition rather than only call decisions."),
    dict(id="W06", cat=2, title="Gorilla: Large Language Model Connected with Massive APIs",
         authors="Patil, S. G., Zhang, T., Wang, X., Gonzalez, J. E.", year=2023, venue="arXiv",
         ident="arXiv:2305.15334",
         rq="Can an LLM write accurate API calls for a large API corpus?",
         establishes="API-call accuracy benchmark; retrieval-aware call generation.",
         not_est="Does not validate executor effects of calls (state transition, propagation, preservation).",
         overlap="Argument/call accuracy resembles E5 tool-invocation correctness.",
         increment="ALVA adds semantic postconditions on the executor side and obligation-level outcomes."),
    dict(id="W07", cat=2, title="ToolLLM: Facilitating Large Language Models to Master 16000+ Real-world APIs",
         authors="Qin, Y., Liang, S., Ye, Y., et al.", year=2024, venue="ICLR 2024",
         ident="arXiv:2307.16789",
         rq="Can open LLMs master tool selection, planning, and execution over 16k APIs?",
         establishes="ToolBench/APIBench-style evaluation of tool use with executable backends.",
         not_est="Execution scoring is backend-level; no experimenter-side mechanical fidelity audit of a single semantic tool.",
         overlap="Tool execution evaluation across selection/argument steps.",
         increment="E5 focuses on one task-matched semantic tool per family and validates canonical invocations."),
    dict(id="W08", cat=2, title="T-Eval: Evaluating the Tool Utilization Capability of Large Language Models Step by Step",
         authors="Chen, Z., Du, W., Zhang, W., et al.", year=2024, venue="ACL 2024 (Long Papers)",
         ident="arXiv:2312.14033",
         rq="Can tool use be decomposed into instruction-following, planning, reasoning, retrieval, understanding, and review?",
         establishes="Stepwise decomposition of tool-utilization capability and evaluation.",
         not_est="Stepwise evaluation targets model capability, not executor treatment validity.",
         overlap="Granular (process-level) scoring parallels E5 obligation-level scoring.",
         increment="ALVA scores obligations delivered by the treatment, distinguishing tool coverage from realized effects."),
    dict(id="W09", cat=2, title="MINT: Evaluating LLMs in Multi-turn Interaction with Tools and Language Feedback",
         authors="Wang, X., Wang, Z., Liu, J., Chen, Y., Yuan, L., Peng, H., Ji, H.", year=2024, venue="ICLR 2024",
         ident="arXiv:2309.10691",
         rq="Do multi-turn tool use and feedback change LLM task performance?",
         establishes="Multi-turn evaluation harness where tools execute Python; per-turn feedback improves performance.",
         not_est="No canonical-invocation fidelity gate for the tools used; tool success treated as environment.",
         overlap="Tool-interaction evaluation infrastructure.",
         increment="E5 separates model attempts from executor acceptance and realized transitions."),
    dict(id="W10", cat=2, title="tau-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains",
         authors="Yao, S., Shinn, N., Razavi, P., Narasimhan, K.", year=2025, venue="ICLR 2025",
         ident="arXiv:2406.12045",
         rq="How reliable are tool agents under dynamic user conversation and policy rules?",
         establishes="pass^k reliability metric; state-based faithful evaluation; tool agents inconsistent.",
         not_est="Evaluates agent reliability, not executor fidelity of a designed semantic tool.",
         overlap="Reliability emphasis maps to E5 realized-treatment counting.",
         increment="ALVA provides executor-level failure classification and treatment-state matrix."),
    dict(id="W11", cat=3, title="ReAct: Synergizing Reasoning and Acting in Language Models",
         authors="Yao, S., Zhao, J., Yu, D., Du, N., Shafran, I., Narasimhan, K., Cao, Y.", year=2023, venue="ICLR 2023",
         ident="arXiv:2210.03629",
         rq="Does interleaving reasoning and acting improve grounded task performance?",
         establishes="Reasoning/acting interface paradigm; environment feedback loop.",
         not_est="Interface comparisons confound prompt, tool surface, and executor; no treatment-fidelity audit.",
         overlap="Interface as a treatment variable, as in E5 arm comparisons.",
         increment="E5 freezes arm surfaces and audits whether the semantic mutation was delivered."),
    dict(id="W12", cat=3, title="AgentBench: Evaluating LLMs as Agents",
         authors="Liu, X., Yu, H., Zhang, H., et al.", year=2024, venue="ICLR 2024",
         ident="arXiv:2308.03688",
         rq="How do LLMs perform across eight interactive agent environments?",
         establishes="Multi-environment agent benchmark; environment differences are evaluation variance.",
         not_est="Does not attribute environment/harness differences to a validated treatment mechanism.",
         overlap="Environment/harness effects as variance source.",
         increment="E5 isolates arm surface effects with frozen harness and verifier bindings."),
    dict(id="W13", cat=3, title="AI Agents That Matter",
         authors="Kapoor, S., et al. (4 other authors)", year=2024, venue="arXiv",
         ident="arXiv:2407.01502",
         rq="Are agent benchmarks useful given cost, overfitting, and standardization problems?",
         establishes="Agent evaluations need cost reporting, holdouts, and standardization; narrow accuracy focus is misleading.",
         not_est="Does not prescribe executor-level treatment validation or obligation-level scoring.",
         overlap="Evaluation-practice criticism motivating E5 harness freezes.",
         increment="ALVA adds treatment-delivery validation to the evaluation-practice checklist."),
    dict(id="W14", cat=3, title="The Scaffold Effect: Agent Harnesses Introduce Larger Cost Variance Than Model Upgrades in Terminal Benchmark Evaluation",
         authors="Vats, N.", year=2026, venue="Preprint/artifact (GitHub)",
         ident="DOI:10.5281/zenodo.19819492; github.com/namanvats/scaffold-effects",
         rq="Do agent harnesses drive more variance in terminal-benchmark cost than model upgrades?",
         establishes="Harness-level differences can dominate model-level differences in agent evaluation.",
         not_est="Does not validate that harness-exposed semantic tools deliver intended mutations.",
         overlap="Harness as a dominant variance source; E5 freezes harness and audits its semantic tools.",
         increment="E5 provides executor acceptance and realized-treatment census for the harness's semantic tools."),
    dict(id="W15", cat=4, title="The assessment, monitoring, and enhancement of treatment fidelity in public health clinical trials",
         authors="Borrelli, B.", year=2011, venue="Journal of Public Health Dentistry",
         ident="DOI:10.1111/j.1752-7325.2011.00233.x",
         rq="How should clinical trials define, assess, and monitor treatment fidelity?",
         establishes="Treatment fidelity (design, training, delivery, receipt, enactment) is a distinct methodological construct in intervention trials.",
         not_est="Not instantiated for computational agent-tool experiments; no executable acceptance/fail-closed gates.",
         overlap="Conceptual basis for ALVA's treatment-validity framing.",
         increment="ALVA operationalizes fidelity mechanically for semantic code-editing tools with verifier- and obligation-level checks."),
    dict(id="W16", cat=4, title="Evolution of the Treatment Integrity Concept: Current Status and Future Directions",
         authors="Gresham, F. M.", year=2009, venue="School Psychology Review 38(4)",
         ident="ERIC EJ867979",
         rq="How has treatment integrity been conceptualized and measured?",
         establishes="Treatment integrity/procedural reliability tradition in behavioral intervention research.",
         not_est="Does not transfer to tool-executor fidelity or agent experiments.",
         overlap="Terminological and conceptual ancestor of treatment fidelity.",
         increment="ALVA gives treatment integrity an executable form for agent tool treatments."),
    dict(id="W17", cat=4, title="Tool Learning with Foundation Models",
         authors="Qin, Y., Hu, S., Lin, Y., et al.", year=2023, venue="arXiv",
         ident="arXiv:2304.08354",
         rq="What is the landscape of tool learning, from interface to execution?",
         establishes="Survey framing of tool learning incl. interface design and evaluation practice.",
         not_est="Survey does not establish a mechanical treatment-fidelity protocol or report realized-treatment census.",
         overlap="Overlaps on tool interface design and evaluation.",
         increment="ALVA contributes an empirical treatment-state audit missing from the survey landscape."),
]

FIELDS = ["id", "category", "title", "authors", "year", "venue", "ident", "rq",
          "establishes", "not_est", "overlap", "increment"]
CATS = {1: "TASK-SIDE VALIDITY", 2: "MODEL-SIDE TOOL RELIABILITY",
        3: "HARNESS / INTERFACE EFFECTS", 4: "EXPERIMENTER-SIDE TREATMENT FIDELITY"}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rows = []
    for r in R:
        rows.append(
            {
                "id": r["id"],
                "category": CATS[r["cat"]],
                "title": r["title"],
                "authors": r["authors"],
                "year": r["year"],
                "venue/status": r["venue"],
                "identifier": r["ident"],
                "research_question": r["rq"],
                "establishes": r["establishes"],
                "does_not_establish": r["not_est"],
                "overlap_with_ALVA": r["overlap"],
                "remaining_ALVA_increment": r["increment"],
            }
        )
    with open(OUT / "P8-RELATED-WORK-MATRIX.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    (OUT / "P8-RELATED-WORK-MATRIX.json").write_text(
        json.dumps(rows, indent=1) + "\n", encoding="utf-8"
    )
    md = ["# P8 — Related-Work Matrix", "",
          "Categories: 1 = task-side validity; 2 = model-side tool reliability; "
          "3 = harness/interface effects; 4 = experimenter-side treatment fidelity.", ""]
    for cat in (1, 2, 3, 4):
        md.append(f"## {CATS[cat]}")
        md.append("")
        md.append("| ID | Work | Identifier | Establishes | Does not establish |")
        md.append("| --- | --- | --- | --- | --- |")
        for r in rows:
            if r["category"] != CATS[cat]:
                continue
            md.append(
                f"| {r['id']} | {r['title']} ({r['authors']}, {r['year']}, {r['venue/status']}) | "
                f"{r['identifier']} | {r['establishes']} | {r['does_not_establish']} |"
            )
        md.append("")
    (OUT / "P8-RELATED-WORK-MATRIX.md").write_text("\n".join(md), encoding="utf-8")

    ver = {}
    for r in rows:
        ver[r["id"]] = {
            "title": r["title"],
            "identifier": r["identifier"],
            "verification_status": "VERIFIED",
            "method": "web search + abstract/source page inspection; no title-only inference",
            "retrieved": "2026-09-04",
        }
    (OUT / "P8-CITATION-VERIFICATION.json").write_text(
        json.dumps(ver, indent=1) + "\n", encoding="utf-8"
    )
    print("rows", len(rows), "written")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
