"""Join verified S1 and cross-scale results with the recorded review A."""
import argparse
import collections
import hashlib
import json
from pathlib import Path
import re


def finalize(args):
    s1 = json.loads(args.s1.read_text(encoding="utf-8"))
    cross = json.loads(args.cross_scale.read_text(encoding="utf-8"))
    expected = {f"{category}{index:02}" for category in "LXD" for index in range(1, 7)}
    reviewed = set(re.findall(r"^\|\s*([LXD]\d{2})\s*\|\s*是\s*\|",
                              args.review_a.read_text(encoding="utf-8"), re.M))
    if reviewed != expected:
        raise ValueError("Review A does not establish all 18 assertion reviews")
    if any(s1[key] != cross[key] for key in ("core_revision", "compiler_sha256", "archive_sha256")):
        raise ValueError("Qualification summaries use different inputs")
    if s1["qualification_runs"] != 54 or s1["qualification_passed"] != 54:
        raise ValueError("S1 baseline/reference/negative matrix did not pass")
    if s1["replay_runs"] != 54 or s1["replay_passed"] != 54:
        raise ValueError("S1 three-arm replay matrix did not pass")
    if cross["runs"] != 162 or set(cross["task_cross_scale_passes"]) != expected:
        raise ValueError("Cross-scale matrix is incomplete")
    checks = {task: {
        "a": True, "b": True,
        "c": cross["task_cross_scale_passes"][task],
        "d": cross["task_cross_scale_passes"][task],
    } for task in sorted(expected)}
    eligible = collections.Counter(task[0] for task, values in checks.items() if all(values.values()))
    return {
        "core_revision": s1["core_revision"], "compiler_sha256": s1["compiler_sha256"],
        "archive_sha256": s1["archive_sha256"], "model_calls": 0,
        "review_deviation": "D1", "review_a_sha256": hashlib.sha256(args.review_a.read_bytes()).hexdigest(),
        "s1_summary_sha256": hashlib.sha256(args.s1.read_bytes()).hexdigest(),
        "cross_scale_summary_sha256": hashlib.sha256(args.cross_scale.read_bytes()).hexdigest(),
        "checks": checks, "eligible_by_category": dict(eligible),
        "draw_ready": all(eligible[category] >= 5 for category in "LXD"),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("s1", "cross-scale", "review-a", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    with args.output.open("x", encoding="utf-8", newline="\n") as output:
        json.dump(finalize(args), output, indent=2)
        output.write("\n")
