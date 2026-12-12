"""Freeze P3-00 evidence references and validate charter boundaries."""
import hashlib
import json
from pathlib import Path
import subprocess


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
START = "f112f37d1da9365731caac1ef4d906973847e941"
SOURCES = {
    "vnext_04f": ROOT / "studies/vnext-04f-prospective-action-drain/results/REPORT.md",
    "p2_03": ROOT / "studies/alva-p2-program-evolution/p2_03_execution_resume_01/results/P2-03-PRIMARY-REPORT.md",
    "p2_03r": ROOT / "studies/alva-p2-program-evolution/p2_03r_source_action_space_reachability/results/P2-03R-REPORT.md",
    "cl_pilot_02": ROOT / "studies/cl-pilot-02-raw-source/results/REPORT.md",
    "cl_mech_02": ROOT / "studies/cl-mech-02-immediate-post-edit-check/results/REPORT.md",
    "cl_mech_03": ROOT / "studies/cl-mech-03-compact-actionable-projection/results/REPORT.md",
    "cl_rep_01": ROOT / "studies/cl-rep-01-compact-projection-replication/results/REPORT.md",
    "cl_mech_04": ROOT / "studies/cl-mech-04-projection-navigation-audit/REPORT.md",
    "cl_mech_05": ROOT / "studies/cl-mech-05-on-demand-navigation/results/REPORT.md",
}


def save(path, value):
    path.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def main():
    start_is_ancestor = subprocess.run(["git", "-C", str(ROOT), "merge-base", "--is-ancestor", START, "HEAD"]).returncode == 0
    charter = (HERE / "CHARTER.md").read_text(encoding="utf-8")
    bindings = {name: {"path": path.relative_to(ROOT).as_posix(), "sha256": hashlib.sha256(path.read_bytes().replace(b"\r\n", b"\n")).hexdigest()}
                for name, path in SOURCES.items()}
    checks = {
        "research_start_is_ancestor": start_is_ancestor,
        "decision_present": "TRANSFER_SUBSTRATE_BEFORE_LANGUAGE_REDESIGN" in charter,
        "explicit_non_claims_present": "Explicit non-claims" in charter,
        "W02_closed": "W02-1/W02-2/W02-3 family is closed" in charter,
        "static_projection_closed": "static projection is closed" in charter,
        "on_demand_navigation_closed": "on-demand navigator is closed" in charter,
        "all_evidence_sources_present": all(path.is_file() for path in SOURCES.values()),
        "model_generation_calls": 0,
    }
    freeze = {"schema": "alva.p3-00.evidence-freeze.v1", "research_start": START,
              "decision": "TRANSFER_SUBSTRATE_BEFORE_LANGUAGE_REDESIGN", "bindings": bindings,
              "closed": ["W02_TASK_FAMILY_FOR_MECHANISM_TUNING", "STATIC_PROJECTION", "ON_DEMAND_NAVIGATION"],
              "model_generation_calls": 0}
    pass_checks = [value for key, value in checks.items() if key != "model_generation_calls"]
    validation = {"schema": "alva.p3-00.validation.v1", "status": "PASS" if all(pass_checks) and checks["model_generation_calls"] == 0 else "FAIL", "checks": checks}
    save(HERE / "EVIDENCE-FREEZE.json", freeze); save(HERE / "VALIDATION.json", validation)
    print(json.dumps(validation, indent=2))
    if validation["status"] != "PASS": raise SystemExit(1)


if __name__ == "__main__": main()
