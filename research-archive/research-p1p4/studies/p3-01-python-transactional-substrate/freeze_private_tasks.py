"""Create private aggregate and public hash-only G1 task manifests."""
import argparse
import hashlib
import json
from pathlib import Path


HERE = Path(__file__).resolve().parent


def canonical(value):
    return (json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--private-dir", type=Path, required=True)
    args = ap.parse_args()
    qualification = json.loads((args.private_dir / "QUALIFICATION.json").read_text(encoding="utf-8"))
    if qualification["status"] != "PASS" or qualification["model_generation_calls"] != 0:
        raise SystemExit("PRIVATE_QUALIFICATION_NOT_PASS")
    private_manifest = {"schema": "alva.p3-01.private-g1-freeze.v1", "status": "QUALIFIED_FROZEN_BEFORE_MODEL_EXECUTION",
                        "tasks": qualification["tasks"], "model_generation_calls": 0}
    private_bytes = canonical(private_manifest)
    (args.private_dir / "G1-FREEZE-MANIFEST.json").write_bytes(private_bytes)
    tasks = []
    for row in qualification["tasks"]:
        item = {"id": row["id"], "public_task_sha256": row["public_task_sha256"],
            "initial_source_tree_sha256": row["baseline"]["tree_sha256"],
            "acceptance_sha256": row["acceptance_sha256"], "regression_sha256": row["regression_sha256"],
            "reference_source_tree_sha256": row["reference"]["tree_sha256"],
            "partial_mutants": [{"name": x["name"], "tree_sha256": x["tree_sha256"]} for x in row["mutants"]],
            "qualification": {"baseline_intended_behavioral_fail": row["baseline"]["task"] == "FAIL",
                "baseline_regression_pass": row["baseline"]["regression"] == "PASS",
                "reference_task_and_regression_pass": row["reference"]["task"] == row["reference"]["regression"] == "PASS",
                "all_partial_mutants_rejected": all(x["task"] == "FAIL" for x in row["mutants"])}}
        if "perturbation" in row:
            item["perturbation"] = {"spec_sha256": row["perturbation"]["spec_sha256"],
                "concurrent_source_tree_sha256": row["perturbation"]["concurrent_tree_sha256"],
                "concurrent_fact_sha256": row["perturbation"]["fact_sha256"],
                "reference_with_concurrent_tree_sha256": row["perturbation"]["reference_with_concurrent"]["tree_sha256"],
                "concurrent_and_combined_reference_qualified": all(v == "PASS" for v in row["perturbation"]["concurrent"].values()) and
                    all(v == "PASS" for k, v in row["perturbation"]["reference_with_concurrent"].items() if k != "tree_sha256")}
        tasks.append(item)
    public = {"schema": "alva.p3-01.private-task-hash-manifest.v2", "status": "QUALIFIED_FROZEN_BEFORE_MODEL_EXECUTION",
        "aggregate_private_freeze_manifest_sha256": hashlib.sha256(private_bytes).hexdigest(),
        "aggregate_private_freeze_manifest_bytes": len(private_bytes), "task_count": len(tasks), "tasks": tasks,
        "hidden_bytes_published": False, "model_visible": False, "model_generation_calls": 0}
    (HERE / "PRIVATE-TASK-MANIFEST.json").write_text(json.dumps(public, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"status": "PASS", "tasks": len(tasks), "aggregate_sha256": public["aggregate_private_freeze_manifest_sha256"]}))


if __name__ == "__main__":
    main()
