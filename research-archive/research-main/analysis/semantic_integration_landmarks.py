#!/usr/bin/env python3
"""Deterministic sequence-level semantic-integration landmarks for CONFIRMATORY-01.

Reads only frozen execution evidence. Counts only `item.completed` events.
No model calls, no mutation of execution artifacts.
"""
import json
import os
import re
import statistics
from pathlib import Path

EXEC = Path(os.environ.get("CONFIRMATORY_EXEC", "/home/ubuntu/replay/confirmatory/execution"))
OUT = Path(os.environ.get(
    "SEMANTIC_INTEGRATION_OUT",
    "/home/ubuntu/replay/confirmatory/SEMANTIC-INTEGRATION-LANDMARKS.json",
))

MUTATION_TOOLS = {
    "create_literal", "create_reference", "create_call", "create_binding",
    "create_block", "create_if", "create_binary", "create_query",
    "construct_expression", "append_step", "replace_expression",
    "add_function", "change_field", "rename_entity", "add_field",
    "add_record_field", "add_param", "add_call_arg", "set_effect",
    "add_cap", "update_record_fields",
}
INSPECTION_TOOLS = {
    "inspect_project", "inspect_module", "inspect_function", "inspect_entity",
    "inspect_body", "inspect_test", "inspect_change_impact",
    "inspect_schema_gaps", "preview_semantic_diff",
}
POST_MUTATION_FAILURES = {"r19", "r37", "r49", "r53", "r64"}

AEP_RE = re.compile(r"aep\.py\s+--port\s+\d+\s+(\S+)")
TARGET_RE = re.compile(
    r"(?:entity|function|module|field|name|parent|child|record|symbol|callee|target)=([^\s&]+)"
)
GENCODE_RE = re.compile(r"(?:\.rs\b|target/(?:debug|release)|generated[_/-]?rust)", re.I)
PROJECT_VERIFY_RE = re.compile(r"\bproject\s+(?:check|build|run|test)\b")


def ok_completed(item):
    agg = item.get("aggregated_output") or ""
    low = agg.lower().replace(" ", "")
    return '"ok":true' in low or "exit=0" in low


def read_completed(session_path):
    out = []
    with open(session_path, errors="replace") as fh:
        for raw in fh:
            raw = raw.strip()
            if not raw:
                continue
            try:
                event = json.loads(raw)
            except Exception:
                continue
            if event.get("type") != "item.completed":
                continue
            item = event.get("item") or {}
            cmd = item.get("command") or ""
            agg = item.get("aggregated_output") or ""
            m = AEP_RE.search(cmd)
            # no-arg AEP tools (commit/check/abort/...) carry the shell's
            # closing quote as the last token; strip it so tool matching works
            tool = m.group(1).rstrip("'\"") if m else None
            out.append({
                "seq": len(out) + 1,
                "command": cmd,
                "output": agg,
                "tool": tool,
                "ok": ok_completed(item),
                "targets": TARGET_RE.findall(cmd),
                "is_project_verify": bool(PROJECT_VERIFY_RE.search(cmd)),
                "is_gencode_inspect": bool(GENCODE_RE.search(cmd)),
            })
    return out


def between(events, lo, hi):
    if lo is None or hi is None:
        return []
    return [e for e in events if lo < e["seq"] < hi]


def after(events, idx):
    if idx is None:
        return []
    return [e for e in events if e["seq"] > idx]


def summarize_run(run, events):
    muts = [e for e in events if e["tool"] in MUTATION_TOOLS and e["ok"]]
    commits = [e for e in events if e["tool"] == "commit_transaction" and e["ok"]]
    checks = [e for e in events if e["tool"] == "check_transaction"]
    failed_checks = [e for e in checks if not e["ok"]]
    inspections = [e for e in events if e["tool"] in INSPECTION_TOOLS]

    first_mut = muts[0]["seq"] if muts else None
    last_mut = muts[-1]["seq"] if muts else None
    first_commit = commits[0]["seq"] if commits else None
    final_commit = commits[-1]["seq"] if commits else None

    post_first = after(events, first_mut)
    post_last = after(events, last_mut)
    pre_first_commit = between(events, first_mut, first_commit)
    pre_final_commit_from_last = between(events, last_mut, final_commit)

    mut_targets = {t for e in muts for t in e["targets"]}
    inspected_before_mut = {
        t for e in inspections if first_mut is not None and e["seq"] < first_mut
        for t in e["targets"]
    }
    inspected_after_mut = {
        t for e in inspections if first_mut is not None and e["seq"] > first_mut
        for t in e["targets"]
    }

    return {
        "run_id": run["run_id"],
        "task": run["task"],
        "arm": run["arm"],
        "rep": run["rep"],
        "avcr": 1 if (run.get("hidden_verifier") is True and run.get("build_ok") is True) else 0,
        "first_mutation_completed_seq": first_mut,
        "last_mutation_completed_seq": last_mut,
        "first_commit_completed_seq": first_commit,
        "final_commit_completed_seq": final_commit,
        "successful_mutations": len(muts),
        "commits": len(commits),
        "checks": len(checks),
        "failed_checks": len(failed_checks),
        "inspect_total": len(inspections),
        "inspect_after_first_mutation": sum(e["tool"] in INSPECTION_TOOLS for e in post_first),
        "inspect_after_last_mutation": sum(e["tool"] in INSPECTION_TOOLS for e in post_last),
        "check_after_first_mutation": sum(e["tool"] == "check_transaction" for e in post_first),
        "check_before_first_commit": sum(e["tool"] == "check_transaction" for e in pre_first_commit),
        "check_between_last_mutation_and_final_commit": sum(
            e["tool"] == "check_transaction" for e in pre_final_commit_from_last
        ),
        "project_verify_after_first_mutation": sum(e["is_project_verify"] for e in post_first),
        "project_verify_after_last_mutation": sum(e["is_project_verify"] for e in post_last),
        "gencode_inspect_after_first_mutation": sum(e["is_gencode_inspect"] for e in post_first),
        "gencode_inspect_after_last_mutation": sum(e["is_gencode_inspect"] for e in post_last),
        "mutation_after_failed_check": any(
            m["seq"] > fc["seq"] for fc in failed_checks for m in muts
        ),
        "mutation_after_first_commit": (
            any(m["seq"] > first_commit for m in muts) if first_commit is not None else False
        ),
        "modified_target_count": len(mut_targets),
        "modified_target_preinspected_count": len(mut_targets & inspected_before_mut),
        "modified_target_reinspected_count": len(mut_targets & inspected_after_mut),
        "modified_target_preinspected_any": bool(mut_targets & inspected_before_mut),
        "modified_target_reinspected_any": bool(mut_targets & inspected_after_mut),
        "target_match_note": "heuristic command-argument match; not proof of semantic dependency",
    }


def mean(xs):
    xs = [x for x in xs if x is not None]
    return statistics.mean(xs) if xs else None


def median(xs):
    xs = [x for x in xs if x is not None]
    return statistics.median(xs) if xs else None


def aggregate(rows):
    numeric = [
        "successful_mutations", "commits", "checks", "failed_checks", "inspect_total",
        "inspect_after_first_mutation", "inspect_after_last_mutation",
        "check_after_first_mutation", "check_before_first_commit",
        "check_between_last_mutation_and_final_commit",
        "project_verify_after_first_mutation", "project_verify_after_last_mutation",
        "gencode_inspect_after_first_mutation", "gencode_inspect_after_last_mutation",
        "modified_target_count", "modified_target_preinspected_count",
        "modified_target_reinspected_count",
    ]
    boolean = [
        "mutation_after_failed_check", "mutation_after_first_commit",
        "modified_target_preinspected_any", "modified_target_reinspected_any",
    ]
    out = {"n": len(rows)}
    for k in numeric:
        vals = [r[k] for r in rows]
        out[k] = {"mean": mean(vals), "median": median(vals)}
    for k in boolean:
        ntrue = sum(bool(r[k]) for r in rows)
        out[k] = {"count_true": ntrue, "rate": ntrue / len(rows) if rows else None}
    return out


def main():
    runlog_path = EXEC / "RUNLOG.json"
    if not runlog_path.exists():
        raise SystemExit(f"missing frozen runlog: {runlog_path}")
    runlog = json.load(open(runlog_path))
    if len(runlog) != 64:
        raise SystemExit(f"expected 64 frozen runs, got {len(runlog)}")

    rows = []
    for run in runlog:
        rd = EXEC / run["task"] / run["arm"].lower() / ("run-%02d" % run["rep"])
        sess = rd / "session.jsonl"
        if not sess.exists():
            raise SystemExit(f"missing session: {sess}")
        rows.append(summarize_run(run, read_completed(sess)))

    treatment = [r for r in rows if r["arm"] == "TREATMENT"]
    t_pass = [r for r in treatment if r["avcr"] == 1]
    t_fail = [r for r in treatment if r["avcr"] == 0]
    post = [r for r in treatment if r["run_id"] in POST_MUTATION_FAILURES]

    if (len(treatment), len(t_pass), len(t_fail), len(post)) != (32, 22, 10, 5):
        raise SystemExit(
            "population mismatch: expected T=32 / PASS=22 / FAIL=10 / post-mutation=5, "
            f"got {len(treatment)}/{len(t_pass)}/{len(t_fail)}/{len(post)}"
        )

    result = {
        "contract": {
            "source": "frozen CONFIRMATORY-01 session.jsonl + RUNLOG.json",
            "events": "item.completed only",
            "mutations": "successful completed AEP mutation tools only",
            "raw_evidence_mutated": False,
            "model_calls": 0,
        },
        "population": {
            "treatment": 32,
            "pass": 22,
            "fail": 10,
            "post_mutation_fail_runs": sorted(POST_MUTATION_FAILURES),
        },
        "aggregate": {
            "TREATMENT_PASS": aggregate(t_pass),
            "TREATMENT_FAIL": aggregate(t_fail),
            "POST_MUTATION_FAIL": aggregate(post),
        },
        "runs": {r["run_id"]: r for r in rows},
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w") as fh:
        json.dump(result, fh, indent=2, sort_keys=True)
        fh.write("\n")
    print("saved:", OUT)
    print("TREATMENT PASS/FAIL:", len(t_pass), len(t_fail))
    print("post-mutation FAIL:", sorted(POST_MUTATION_FAILURES))


if __name__ == "__main__":
    main()
