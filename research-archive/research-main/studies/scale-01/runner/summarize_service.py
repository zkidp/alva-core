"""Verify the selected 180 public-service witnesses and expose no task contents."""
import argparse
from collections import Counter
import hashlib
import json
from pathlib import Path


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def summarize(args):
    draw = json.loads(args.draw.read_bytes())
    h3_path = getattr(args, "h3_prompts", None)
    h3 = json.loads(h3_path.read_bytes()) if h3_path else None
    tasks = sorted(task for group in draw["draw"].values() for task in [group["pilot"], *group["formal"]])
    assert len(tasks) == len(set(tasks)) == 15
    rows = [json.loads(line) for line in args.receipts.read_text(encoding="utf-8").splitlines() if line.strip()]
    expected = {(size, task, arm) for size in ("S1", "S2", "S3", "S4") for task in tasks for arm in ("T0", "T1", "N")}
    assert len(rows) == len(expected) == 180
    assert {(r["size"], r["task"], r["arm"]) for r in rows} == expected
    revisions, feedback, results = {}, {}, []
    binary = sha(args.compiler)
    for row in rows:
        if h3:
            assert row["h3_binding_sha256"] == h3["arms"][row["arm"]]["binding_sha256"]
        p, published, evaluated, service = row["prepared"], row["published"], row["evaluation"], row["service"]
        assert row["passed"] and p["status"] == "PREPARED" and published["status"] == "PUBLISHED"
        assert published["fresh_authority_matches"] is True and evaluated["status"] == "PASS"
        assert all(p["checks"][k] == evaluated["checks"][k] == "PASS" for k in ("check", "build", "test"))
        assert evaluated["tested_snapshot_sha256"]
        assert published["test_receipt_sha256"] == hashlib.sha256(json.dumps(
            evaluated, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()).hexdigest()
        revision = published["commit"]["revision"]
        assert revision == evaluated["project_revision"]
        assert service["binary_sha256"] == binary
        tools = service["tools"]
        assert [t["name"] for t in tools] == ["revision", "prepare_change", "publish_change"]
        assert [t["status"] for t in tools] == ["READY", "PREPARED", "PUBLISHED"]
        assert all(0 < t["reply_bytes"] <= 12000 and t["reply_tokens"] > 0 for t in tools)
        key = row["size"], row["task"]
        assert revisions.setdefault(key, revision) == revision
        decisions = p["checks"], p["scope"], published["fresh_authority_matches"]
        assert feedback.setdefault(key, decisions) == decisions
        results.append({"size": row["size"], "task": row["task"], "arm": row["arm"],
                        "passed": True, "published_revision": revision, "checks": evaluated["checks"],
                        "reply_tokens": sum(t["reply_tokens"] for t in tools)})
    summary = {"runner_revision": args.runner_revision, "core_revision": args.core_revision,
            "compiler_sha256": binary, "draw_sha256": sha(args.draw),
            "raw_receipt_sha256": sha(args.receipts), "runs": 180, "passed": 180,
            "model_calls": 0, "identical_revisions_across_arms": True,
            "identical_validation_decisions_across_arms": True,
            "passed_by_size": dict(Counter(r["size"] for r in rows)),
            "scope": "Public dispatcher modification/publish witnesses. These are not navigation paths or WP5 minimum costs.",
            "witnesses": results}
    if h3:
        summary["h3_prompts_manifest_sha256"] = sha(h3_path)
        summary["bound_cells_by_arm"] = dict(Counter(r["arm"] for r in rows))
    return summary


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("receipts", "compiler", "draw", "output"):
        p.add_argument("--" + name, type=Path, required=True)
    for name in ("runner-revision", "core-revision"):
        p.add_argument("--" + name, required=True)
    p.add_argument("--h3-prompts", type=Path)
    args = p.parse_args()
    result = summarize(args)
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, indent=2)
        stream.write("\n")
