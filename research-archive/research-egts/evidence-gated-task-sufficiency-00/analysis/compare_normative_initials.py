#!/usr/bin/env python3
"""Compare two frozen independent UNC/LCR initial adjudication records."""

from __future__ import annotations

import argparse
import hashlib
import json
import tempfile
from collections import Counter
from pathlib import Path
from typing import Any


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def write_json(path: Path, value: Any) -> None:
    payload = (json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n").encode()
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=path.name + ".", delete=False) as handle:
        handle.write(payload)
        temporary = Path(handle.name)
    temporary.replace(path)


def write_text(path: Path, value: str) -> None:
    path.write_text(value.rstrip() + "\n", encoding="utf-8", newline="\n")


def kappa(first: list[str], second: list[str]) -> float:
    labels = sorted(set(first) | set(second))
    observed = sum(a == b for a, b in zip(first, second)) / len(first)
    ca, cb = Counter(first), Counter(second)
    expected = sum((ca[label] / len(first)) * (cb[label] / len(second)) for label in labels)
    return 1.0 if expected == 1.0 and observed == 1.0 else (observed - expected) / (1 - expected)


def compare(kind: str, units: list[dict[str, Any]], first: list[dict[str, Any]], second: list[dict[str, Any]]) -> tuple[dict[str, Any], list[dict[str, Any]]]:
    decisions_1 = [item["decision"] for item in first]
    decisions_2 = [item["decision"] for item in second]
    disagreements = []
    for unit, left, right in zip(units, first, second):
        if left["decision"] != right["decision"]:
            disagreements.append({
                "kind": kind,
                "unit": unit,
                "adjudicator_1": left,
                "adjudicator_2": right,
            })
    agreement = len(units) - len(disagreements)
    return {
        "units": len(units),
        "exact_agreement_count": agreement,
        "exact_agreement_rate": agreement / len(units),
        "cohens_kappa": kappa(decisions_1, decisions_2),
        "adjudicator_1_counts": dict(sorted(Counter(decisions_1).items())),
        "adjudicator_2_counts": dict(sorted(Counter(decisions_2).items())),
        "disagreement_count": len(disagreements),
    }, disagreements


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("first", type=Path)
    parser.add_argument("second", type=Path)
    parser.add_argument("--study-root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.study_root.resolve()
    directory = root / "model-results" / "final-20260826" / "normative-adjudication"
    first = json.loads(args.first.read_text(encoding="utf-8"))
    second = json.loads(args.second.read_text(encoding="utf-8"))
    unc_units = json.loads((directory / "UNC-UNITS.json").read_text(encoding="utf-8"))["units"]
    lcr_units = json.loads((directory / "LCR-UNITS.json").read_text(encoding="utf-8"))["units"]
    unc_summary, unc_disagreements = compare("UNC", unc_units, first["unc_records"], second["unc_records"])
    lcr_summary, lcr_disagreements = compare("LCR", lcr_units, first["lcr_records"], second["lcr_records"])
    result = {
        "schema_version": 1,
        "status": "PRE_RESOLUTION_COMPARISON_COMPLETE",
        "adjudicator_1_sha256": sha256(args.first),
        "adjudicator_2_sha256": sha256(args.second),
        "unc": unc_summary,
        "lcr": lcr_summary,
        "disagreements": unc_disagreements + lcr_disagreements,
    }
    json_path = directory / "PRE-RESOLUTION-COMPARISON.json"
    write_json(json_path, result)
    lines = [
        "# 00A UNC/LCR Pre-resolution Comparison",
        "",
        "| outcome | units | exact agreement | Cohen's κ | disagreements |",
        "|---|---:|---:|---:|---:|",
        f"| UNC | {unc_summary['units']} | {unc_summary['exact_agreement_count']}/{unc_summary['units']} ({unc_summary['exact_agreement_rate']:.3%}) | {unc_summary['cohens_kappa']:.6f} | {unc_summary['disagreement_count']} |",
        f"| LCR | {lcr_summary['units']} | {lcr_summary['exact_agreement_count']}/{lcr_summary['units']} ({lcr_summary['exact_agreement_rate']:.3%}) | {lcr_summary['cohens_kappa']:.6f} | {lcr_summary['disagreement_count']} |",
        "",
        "Every disagreement is preserved in the JSON record for third-adjudicator resolution.",
    ]
    write_text(directory / "PRE-RESOLUTION-COMPARISON.md", "\n".join(lines))
    print("normative_initial_comparison=PASS")
    print(f"UNC agreement={unc_summary['exact_agreement_count']}/{unc_summary['units']} kappa={unc_summary['cohens_kappa']:.6f} disagreements={unc_summary['disagreement_count']}")
    print(f"LCR agreement={lcr_summary['exact_agreement_count']}/{lcr_summary['units']} kappa={lcr_summary['cohens_kappa']:.6f} disagreements={lcr_summary['disagreement_count']}")


if __name__ == "__main__":
    main()
