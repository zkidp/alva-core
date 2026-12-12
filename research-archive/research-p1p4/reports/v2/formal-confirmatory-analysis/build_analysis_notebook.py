#!/usr/bin/env python3
"""Build the reproducible companion notebook without requiring nbformat."""

from __future__ import annotations

import json
from pathlib import Path


OUT = Path(__file__).resolve().parent


def markdown(source: str) -> dict:
    return {"cell_type": "markdown", "metadata": {}, "source": source.splitlines(keepends=True)}


def code(source: str) -> dict:
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": source.splitlines(keepends=True),
    }


def main() -> int:
    aggregate = json.loads((OUT / "FORMAL-CONFIRMATORY-ANALYSIS.json").read_text(encoding="utf-8"))
    ss1 = json.loads((OUT / "SS1-FORMAL-CONFIRMATORY-ANALYSIS.json").read_text(encoding="utf-8"))
    ss2 = json.loads((OUT / "SS2-FORMAL-CONFIRMATORY-ANALYSIS.json").read_text(encoding="utf-8"))
    ss3 = json.loads((OUT / "SS3-FORMAL-CONFIRMATORY-ANALYSIS.json").read_text(encoding="utf-8"))
    tl_dr = (
        "# ALVA V2 Formal Confirmatory Analysis\n\n"
        "## tl;dr\n\n"
        f"Frozen disposition: **{aggregate['overall_disposition']}**. "
        f"SS1 primary={ss1['confirmatory_primary']} but final={ss1['final_study_disposition']}; "
        f"SS2={ss2['final_study_disposition']}; SS3={ss3['final_study_disposition']}. "
        "This notebook uses zero model calls and reruns the deterministic analysis from frozen evidence.\n"
    )
    cells = [
        markdown(tl_dr),
        markdown(
            "## Context & Methods\n\n"
            "The inferential unit is the task. The notebook invokes the frozen analysis implementation, which applies the preregistered one-sided paired task-level t tests and writes only derived outputs.\n\n"
            "### Key Assumptions\n\n"
            "All 2,448 sealed session dispositions and all 432 SS3 integration groups are used. No task is excluded, no missing value is imputed, and no safety-rate extraction rule is created after outcome access.\n"
        ),
        code(
            "from pathlib import Path\n"
            "import hashlib, json, subprocess, sys\n"
            "OUT = Path.cwd()\n"
            "REPO = OUT.parents[2]\n"
            "RESULTS = REPO / 'studies/alva-substrate-studies-v2/formal-luna-v2/repair-01/completed-results/FORMAL-SESSION-RESULTS-COMPLETE.jsonl'\n"
            "assert hashlib.sha256(RESULTS.read_bytes()).hexdigest() == 'd1cce82325030759971fd491f82a0fed1f60099331e87a552389e8baaa2db0a7'\n"
            "print('Frozen input hash verified')\n"
        ),
        markdown("## Data\n\nThe source is the immutable completed formal result resolver and its sealed session/integration evidence."),
        code(
            "subprocess.run([sys.executable, str(OUT / 'compute_formal_confirmatory_analysis.py')], cwd=REPO, check=True, capture_output=True, text=True)\n"
            "task_rows = sum(1 for _ in (OUT / 'FORMAL-CONFIRMATORY-TASK-LEVEL.jsonl').open(encoding='utf-8'))\n"
            "print({'task_level_rows': task_rows, 'expected': 288})\n"
        ),
        markdown("## Results"),
        code(
            "aggregate = json.loads((OUT / 'FORMAL-CONFIRMATORY-ANALYSIS.json').read_text(encoding='utf-8'))\n"
            "ss1 = json.loads((OUT / 'SS1-FORMAL-CONFIRMATORY-ANALYSIS.json').read_text(encoding='utf-8'))\n"
            "ss2 = json.loads((OUT / 'SS2-FORMAL-CONFIRMATORY-ANALYSIS.json').read_text(encoding='utf-8'))\n"
            "ss3 = json.loads((OUT / 'SS3-FORMAL-CONFIRMATORY-ANALYSIS.json').read_text(encoding='utf-8'))\n"
            "summary = {\n"
            "  'overall': aggregate['overall_disposition'],\n"
            "  'SS1': {'correctness_mean': ss1['co_primary_correctness']['mean'], 'correctness_p': ss1['co_primary_correctness']['p_value'], 'token_log_mean': ss1['co_primary_token_economy']['mean'], 'token_p': ss1['co_primary_token_economy']['p_value'], 'final': ss1['final_study_disposition']},\n"
            "  'SS2': {'R_minus_S': ss2['primary_R_minus_S']['mean'], 'p': ss2['primary_R_minus_S']['p_value'], 'final': ss2['final_study_disposition']},\n"
            "  'SS3': {'A_minus_G': ss3['primary_A_minus_G']['mean'], 'p': ss3['primary_A_minus_G']['p_value'], 'final': ss3['final_study_disposition']},\n"
            "}\n"
            "print(json.dumps(summary, indent=2))\n"
        ),
        markdown(
            "## Takeaways\n\n"
            "SS1 clears both statistical co-primary boundaries, but its final PASS is held because the frozen result schema cannot evaluate the required invalid/rejected-mutation-rate safety sentinel. SS2 and SS3 fail their primary hypotheses. SS3's directly recorded fail-closed safety checks pass. These dispositions are frozen without threshold changes or post-hoc candidate exclusions.\n"
        ),
    ]
    for index, cell in enumerate(cells, start=1):
        cell["id"] = f"alva-formal-{index:02d}"
    notebook = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python", "version": "3.12"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    (OUT / "FORMAL-CONFIRMATORY-ANALYSIS.ipynb").write_text(
        json.dumps(notebook, indent=1, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
