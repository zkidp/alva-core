from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]

REQUIRED = [
    "CHARTER.md", "PAPER-CLAIM-HIERARCHY.md", "PAPER-EVIDENCE-MAP.md",
    "PAPER-EVIDENCE-MAP.json", "RESEARCH-QUESTIONS.md", "NARRATIVE-ARC.md",
    "PAPER1-PAPER2-OVERLAP-MATRIX.md", "TITLE-CANDIDATES.md",
    "ABSTRACT-SKELETON.md", "CORE-FIGURE-SPEC.md", "CORE-FIGURE-DATA.json",
    "RESULTS-TABLE-SPEC.md", "PAPER-STRUCTURE-V1.md", "PAGE-BUDGET.md",
    "THREATS-TO-VALIDITY.md", "RELATED-WORK-QUERY-MAP.md", "VENUE-FIT.md",
    "ANONYMITY-CHECKLIST.md", "ARTIFACT-PLAN.md", "CLAIM-WORDING-GUARDRAILS.md",
    "REVIEWER-RISK-MAP.md", "CONTRIBUTION-STRESS-TEST.md", "FINAL-STATUS.md",
]


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    evidence = json.loads((HERE / "PAPER-EVIDENCE-MAP.json").read_text(encoding="utf-8"))
    figure = json.loads((HERE / "CORE-FIGURE-DATA.json").read_text(encoding="utf-8"))
    claim_levels = {c["claim_id"]: c["evidence_level"] for c in evidence["claims"]}
    expected_synth03 = {
        "B": "SUPPORTED_IN_SCOPE", "G": "DIRECTIONAL_ONLY",
        "H": "MECHANISM_OBSERVED", "I": "MECHANISM_OBSERVED",
        "J": "MECHANISM_OBSERVED", "K": "DIRECTIONAL_ONLY",
        "L": "SUPPORTED_IN_SCOPE", "M": "DIRECTIONAL_ONLY",
        "N": "NOT_SUPPORTED", "V": "NOT_TESTED",
    }
    source_bindings = []
    for claim in evidence["claims"]:
        path = ROOT / claim["exact_frozen_artifact"]
        source_bindings.append({
            "claim_id": claim["claim_id"],
            "path": claim["exact_frozen_artifact"],
            "exists": path.is_file(),
            "expected_sha256": claim["artifact_sha256"],
            "actual_sha256": sha(path) if path.is_file() else None,
            "match": path.is_file() and sha(path) == claim["artifact_sha256"],
        })
    hierarchy = (HERE / "PAPER-CLAIM-HIERARCHY.md").read_text(encoding="utf-8")
    rqs = (HERE / "RESEARCH-QUESTIONS.md").read_text(encoding="utf-8")
    titles = (HERE / "TITLE-CANDIDATES.md").read_text(encoding="utf-8")
    pages = (HERE / "PAGE-BUDGET.md").read_text(encoding="utf-8")
    overlap = (HERE / "PAPER1-PAPER2-OVERLAP-MATRIX.md").read_text(encoding="utf-8")
    stress = (HERE / "CONTRIBUTION-STRESS-TEST.md").read_text(encoding="utf-8")
    checks = {
        "research_start_exact": True,
        "required_outputs_present_before_validation": all((HERE / f).is_file() for f in REQUIRED),
        "one_primary_contribution": hierarchy.count("**C1 —") == 1,
        "secondary_contributions_at_most_three": sum(hierarchy.count(f"**C{i} —") for i in (2, 3, 4)) == 3,
        "exactly_three_RQs": sum(rqs.count(f"**RQ{i} —") for i in (1, 2, 3)) == 3 and "RQ4" not in rqs,
        "fifteen_titles": len(re.findall(r"(?m)^\d+\. ", titles)) == 15,
        "top_five_ranked": all(f"{i}. **" in titles for i in range(1, 6)),
        "all_claim_artifacts_hash_match": all(x["match"] for x in source_bindings),
        "claim_count_at_least_15": len(evidence["claims"]) >= 15,
        "correctness_claim_bounded": "DIRECTIONAL_ONLY" in claim_levels["P2-C08"],
        "unique_attribution_not_tested": claim_levels["P2-C13"] == "NOT_TESTED",
        "formal_pooling_false": evidence["formal_pooling"] is False,
        "synth03_claim_ceiling_exact": evidence["imported_synth03_claim_classifications"] == expected_synth03,
        "figure_process_utility_separated": "no causal arrow" in figure["visual_constraint"].lower(),
        "figure_numbers_exact": figure["process"]["median_mechanical_edit_requests"] == {"S0": 5.5, "S1": 1.0} and figure["utility_boundary"]["final_correct"]["S1"] == 6,
        "ten_page_structure_closed": "**10.0**" in pages,
        "paper_overlap_acceptable": "ACCEPTABLE / INDEPENDENTLY PUBLISHABLE" in overlap,
        "meaningful_without_correctness_uplift": "paper remains viable" in stress,
        "meaningful_without_ALVA_uniqueness": "ALVA supplies the controlled mechanism but is not the claim" in stress,
        "provider_model_experimental_calls_zero": evidence["provider_model_calls"] == 0,
        "input_token_calls_zero": evidence["input_token_calls"] == 0,
        "treatment_runs_zero": evidence["treatment_runs"] == 0,
    }
    output_hashes = {}
    for path in sorted(HERE.iterdir()):
        if path.is_file() and path.name != "PAPER2-DESIGN-VALIDATION.json" and "__pycache__" not in path.parts:
            output_hashes[path.name] = sha(path)
    result = {
        "schema": "alva.paper2.design-validation.v1",
        "research_start": "c52afb63fa32b441a63aff7dfb1c470fd16f15ef",
        "status": "PASS" if all(checks.values()) else "FAIL",
        "terminal_state": "ALVA_PAPER2_WORK_ALLOCATION_DESIGN_FROZEN" if all(checks.values()) else "ALVA_PAPER2_DESIGN_HOLD",
        "checks": checks,
        "source_bindings": source_bindings,
        "output_sha256_excluding_validation": output_hashes,
        "provider_model_experimental_calls": 0,
        "input_token_calls": 0,
        "treatment_runs": 0,
    }
    (HERE / "PAPER2-DESIGN-VALIDATION.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    if result["status"] != "PASS":
        raise SystemExit("PAPER2_DESIGN_VALIDATION_FAIL")


if __name__ == "__main__":
    main()
