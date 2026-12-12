#!/usr/bin/env python3
"""Zero-model SWE-bench qualification for the P1 transfer population.

The script intentionally has no provider/model integration.  It evaluates a
deterministic candidate order on the fixed Linux backend, archives every
official harness result to NAS, and retains the first three qualified instances
from each preferred repository.  Candidate-local failures are retained and do
not alter the ordering.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import time
from typing import Any

from datasets import load_dataset


PREFERRED_REPOS = (
    "django/django",
    "sympy/sympy",
    "scikit-learn/scikit-learn",
    "astropy/astropy",
)
MIN_FREE_BYTES = 20 * 1024**3
NOOP_PATCH = """diff --git a/.alva_qualification_noop b/.alva_qualification_noop
new file mode 100644
index 0000000..af00c3b
--- /dev/null
+++ b/.alva_qualification_noop
@@ -0,0 +1 @@
+P1 transfer zero-model qualification marker
"""


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = json.dumps(value, indent=2, sort_keys=True) + "\n"
    temporary = path.with_suffix(path.suffix + ".tmp")
    temporary.write_text(payload, encoding="utf-8")
    temporary.replace(path)


def disk_free(path: Path) -> int:
    return shutil.disk_usage(path).free


def report_pass(report: dict[str, Any], instance_id: str, expected_resolved: bool) -> bool:
    completed = instance_id in report.get("completed_ids", [])
    errored = instance_id in report.get("error_ids", [])
    resolved = instance_id in report.get("resolved_ids", [])
    unresolved = instance_id in report.get("unresolved_ids", [])
    return completed and not errored and (resolved if expected_resolved else unresolved)


def run_evaluation(
    *,
    python: Path,
    swebench_repo: Path,
    dataset_name: str,
    instance_id: str,
    prediction: str,
    model_name: str,
    run_id: str,
    work_root: Path,
    archive_root: Path,
    clean: bool,
) -> dict[str, Any]:
    run_root = work_root / run_id
    run_root.mkdir(parents=True, exist_ok=False)
    predictions = run_root / "predictions.json"
    write_json(
        predictions,
        [
            {
                "instance_id": instance_id,
                "model_name_or_path": model_name,
                "model_patch": prediction,
            }
        ],
    )
    started = time.time()
    command = [
        str(python),
        "-m",
        "swebench.harness.run_evaluation",
        "--dataset_name",
        dataset_name,
        "--split",
        "test",
        "--instance_ids",
        instance_id,
        "--predictions_path",
        str(predictions),
        "--max_workers",
        "1",
        "--timeout",
        "1800",
        "--cache_level",
        "base",
        "--clean",
        "true" if clean else "false",
        "--run_id",
        run_id,
    ]
    environment = os.environ.copy()
    completed = subprocess.run(
        command,
        cwd=run_root,
        env=environment,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        timeout=2400,
    )
    (run_root / "harness-output.txt").write_text(completed.stdout, encoding="utf-8")
    elapsed = time.time() - started
    expected_report = run_root / f"{model_name}.{run_id}.json"
    report = json.loads(expected_report.read_text(encoding="utf-8")) if expected_report.exists() else None
    destination = archive_root / run_id
    shutil.copytree(run_root, destination)
    manifest = []
    for artifact in sorted(destination.rglob("*")):
        if artifact.is_file():
            manifest.append(
                {
                    "path": artifact.relative_to(destination).as_posix(),
                    "bytes": artifact.stat().st_size,
                    "sha256": sha256_file(artifact),
                }
            )
    write_json(destination / "ARCHIVE-MANIFEST.json", manifest)
    return {
        "run_id": run_id,
        "returncode": completed.returncode,
        "elapsed_seconds": round(elapsed, 3),
        "report": report,
        "archive": str(destination),
        "archive_manifest_sha256": sha256_file(destination / "ARCHIVE-MANIFEST.json"),
        "free_bytes_after": disk_free(Path("/var/lib/docker")),
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--swebench-repo", type=Path, required=True)
    parser.add_argument("--python", type=Path, required=True)
    parser.add_argument("--candidate-universe", type=Path, required=True)
    parser.add_argument("--work-root", type=Path, required=True)
    parser.add_argument("--archive-root", type=Path, required=True)
    parser.add_argument("--result", type=Path, required=True)
    parser.add_argument("--dataset", default="princeton-nlp/SWE-bench_Verified")
    parser.add_argument(
        "--harness-dataset",
        default=None,
        help="Pinned local JSON dataset passed to the official harness",
    )
    parser.add_argument("--dataset-revision", required=True)
    args = parser.parse_args()

    args.work_root.mkdir(parents=True, exist_ok=True)
    args.archive_root.mkdir(parents=True, exist_ok=True)
    universe = json.loads(args.candidate_universe.read_text(encoding="utf-8"))
    if isinstance(universe, dict):
        candidates = universe.get("candidates", universe.get("instances", []))
    else:
        candidates = universe
    ordered_ids = [item["instance_id"] if isinstance(item, dict) else item for item in candidates]
    dataset = load_dataset(args.dataset, split="test", revision=args.dataset_revision)
    rows = {row["instance_id"]: row for row in dataset}

    by_repo: dict[str, list[str]] = {repo: [] for repo in PREFERRED_REPOS}
    for instance_id in ordered_ids:
        row = rows.get(instance_id)
        if row and row["repo"] in by_repo:
            by_repo[row["repo"]].append(instance_id)

    result: dict[str, Any] = {
        "schema": "ALVA_P1_TRANSFER_QUALIFICATION_V1",
        "scientific_model_calls": 0,
        "input_token_calls": 0,
        "candidate_universe_sha256": sha256_file(args.candidate_universe),
        "dataset": args.dataset,
        "dataset_revision": args.dataset_revision,
        "harness_dataset": args.harness_dataset or args.dataset,
        "harness_dataset_sha256": (
            sha256_file(Path(args.harness_dataset)) if args.harness_dataset else None
        ),
        "preferred_repositories": list(PREFERRED_REPOS),
        "qualification_policy": {
            "membership": "first three qualified per repository in frozen candidate order",
            "base_repetitions": 2,
            "gold_repetitions": 2,
            "max_workers": 1,
            "timeout_seconds": 1800,
            "cache_level": "base",
            "cleanup_after_candidate": True,
            "minimum_local_free_bytes": MIN_FREE_BYTES,
        },
        "started_unix": time.time(),
        "candidates": [],
        "selected": {},
        "status": "RUNNING",
    }
    write_json(args.result, result)

    for repo in PREFERRED_REPOS:
        selected: list[str] = []
        for instance_id in by_repo[repo]:
            if len(selected) == 3:
                break
            free_before = disk_free(Path("/var/lib/docker"))
            if free_before < MIN_FREE_BYTES:
                result["status"] = "HOLD_LOCAL_CAPACITY_RESERVE"
                result["hold_instance_id"] = instance_id
                result["free_bytes"] = free_before
                write_json(args.result, result)
                return 2
            row = rows[instance_id]
            slug = instance_id.lower().replace("__", "-").replace("_", "-")
            entry: dict[str, Any] = {
                "instance_id": instance_id,
                "repo": repo,
                "version": row.get("version"),
                "base_commit": row["base_commit"],
                "problem_statement_available": bool(row.get("problem_statement")),
                "fresh_checkout_bound": bool(row.get("base_commit")),
                "secret_required": False,
                "ordinary_text_edit_path": True,
                "free_bytes_before": free_before,
                "runs": [],
            }
            try:
                plans = (
                    ("base-1", NOOP_PATCH, "p1qualification-base", False, False),
                    ("base-2", NOOP_PATCH, "p1qualification-base", False, False),
                    ("gold-1", row["patch"], "p1qualification-gold", True, False),
                    ("gold-2", row["patch"], "p1qualification-gold", True, True),
                )
                for label, patch, model_name, expected_resolved, clean in plans:
                    run_id = f"p1qual-{slug}-{label}"
                    run = run_evaluation(
                        python=args.python,
                        swebench_repo=args.swebench_repo,
                        dataset_name=args.harness_dataset or args.dataset,
                        instance_id=instance_id,
                        prediction=patch,
                        model_name=model_name,
                        run_id=run_id,
                        work_root=args.work_root,
                        archive_root=args.archive_root,
                        clean=clean,
                    )
                    run["expected_resolved"] = expected_resolved
                    run["disposition_pass"] = bool(
                        run["returncode"] == 0
                        and run["report"] is not None
                        and report_pass(run["report"], instance_id, expected_resolved)
                    )
                    entry["runs"].append(run)
                    if not run["disposition_pass"]:
                        break
                entry["qualified"] = len(entry["runs"]) == 4 and all(
                    run["disposition_pass"] for run in entry["runs"]
                )
            except (subprocess.TimeoutExpired, Exception) as exc:
                entry["qualified"] = False
                entry["qualification_exception_type"] = type(exc).__name__
                entry["qualification_exception"] = str(exc)
            entry["free_bytes_after"] = disk_free(Path("/var/lib/docker"))
            result["candidates"].append(entry)
            if entry["qualified"]:
                selected.append(instance_id)
            result["selected"][repo] = selected
            write_json(args.result, result)
        if len(selected) < 3:
            result["status"] = "PREFERRED_REPOSITORY_EXHAUSTED"
            result["fallback_required_for"] = repo
            write_json(args.result, result)
            return 3

    result["finished_unix"] = time.time()
    result["status"] = "PASS"
    result["formal_task_ids"] = [task for repo in PREFERRED_REPOS for task in result["selected"][repo]]
    result["qualification_count"] = len(result["candidates"])
    write_json(args.result, result)
    return 0


if __name__ == "__main__":
    sys.exit(main())
