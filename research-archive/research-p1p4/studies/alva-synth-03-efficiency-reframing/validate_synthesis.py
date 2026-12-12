import hashlib
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parent
REQUIRED = [
    "CHARTER.md",
    "PROGRAM-CLAIM-EVIDENCE-MAP.json",
    "PROGRAM-CLAIM-EVIDENCE-MAP.md",
    "EFF-01-INTERPRETATION.md",
    "CORRECTNESS-BOUNDARY.md",
    "EFFICIENCY-EVIDENCE.md",
    "MECHANISM-SYNTHESIS.md",
    "PUBLICATION-FRAMINGS.md",
    "RECOMMENDED-PUBLICATION-FRAMING.md",
    "ALVA-ECO-01-PROPOSED-CONFIRMATORY-DESIGN.md",
    "FINAL-STATUS.md",
    "VALIDATION.json",
]
ALLOWED = {
    "SUPPORTED_IN_SCOPE",
    "DIRECTIONAL_ONLY",
    "MECHANISM_OBSERVED",
    "NOT_SUPPORTED",
    "FALSIFIED_IN_TESTED_SCOPE",
    "NOT_TESTED",
    "INVALIDATED_BY_DESIGN_DEFECT",
}


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> None:
    checks = {}
    checks["required_outputs_present"] = all((ROOT / name).is_file() for name in REQUIRED)
    claim_map = json.loads((ROOT / "PROGRAM-CLAIM-EVIDENCE-MAP.json").read_text(encoding="utf-8"))
    claims = claim_map["claims"]
    checks["claim_ids_unique"] = len({row["id"] for row in claims}) == len(claims)
    checks["all_claims_have_exactly_one_allowed_classification"] = all(
        isinstance(row.get("classification"), str) and row["classification"] in ALLOWED for row in claims
    )
    checks["required_claims_A_through_N_present"] = set("ABCDEFGHIJKLMN").issubset({row["id"] for row in claims})
    checks["no_formal_pooling"] = claim_map["formal_pooling"] is False
    checks["zero_calls_in_claim_map"] = claim_map["provider_model_calls"] == 0 and claim_map["input_token_calls"] == 0
    status = (ROOT / "FINAL-STATUS.md").read_text(encoding="utf-8")
    checks["terminal_state_present"] = "ALVA_SYNTH_03_EFFICIENCY_CLAIM_READY_FOR_CONFIRMATORY_DESIGN" in status
    checks["correctness_boundary_present"] = "CORRECTNESS_UPLIFT_NOT_ESTABLISHED" in status
    checks["eff01_primary_preserved"] = "ALVA_EFF_01_NO_DEVELOPMENTAL_UTILITY_SIGNAL" in status
    checks["eff01_mechanism_preserved"] = "ALVA_EFF_01_BUDGET_TRANSFER_PATHWAY_OBSERVED" in status
    design = (ROOT / "ALVA-ECO-01-PROPOSED-CONFIRMATORY-DESIGN.md").read_text(encoding="utf-8")
    checks["eco_design_not_authorized"] = "NOT AUTHORIZED FOR EXECUTION" in design
    checks["no_formal_n_selected"] = "No formal N" in design
    checks["hard_safety_guardrail_present"] = "Safety hard guardrail" in design
    checks["conventional_comparator_present"] = "AST/LSP/refactoring-assisted" in design
    checks["second_model_replication_present"] = "Second-model replication" in design
    validation = json.loads((ROOT / "VALIDATION.json").read_text(encoding="utf-8"))
    checks["validation_status_pass"] = validation["status"] == "PASS"
    checks["declared_generated_hashes_match"] = all(
        digest(ROOT / name) == expected
        for name, expected in validation["generated_output_sha256_excluding_validation"].items()
        if name != "validate_synthesis.py"
    ) and digest(ROOT / "validate_synthesis.py") == validation["generated_output_sha256_excluding_validation"]["validate_synthesis.py"]
    repo = ROOT.parents[1]
    checks["current_evidence_hashes_match"] = all(
        digest(repo / path) == expected
        for path, expected in validation["current_ancestry_evidence_sha256"].items()
    )
    checks["historical_git_object_bindings_match"] = all(
        subprocess.check_output(
            ["git", "rev-parse", f"{row['commit']}:{row['path']}"],
            cwd=repo,
            text=True,
        ).strip() == row["blob"]
        for row in validation["historical_git_object_bindings"]
    )
    checks["all_checks_pass"] = all(checks.values())
    output = {
        "schema": "alva.synth-03.validation-preview.v1",
        "checks": checks,
        "output_sha256": {name: digest(ROOT / name) for name in REQUIRED},
    }
    print(json.dumps(output, indent=2, sort_keys=True))
    if not checks["all_checks_pass"]:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
