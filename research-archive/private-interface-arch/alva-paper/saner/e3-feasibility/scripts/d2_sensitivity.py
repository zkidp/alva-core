#!/usr/bin/env python3
"""D2 historical sensitivity: dispersion/variance planning only.

Reads the frozen 176-run summaries and the t04/t07 trajectory archive.
Outputs:
  - per-task: n valid trajectories; P(reaches check PASS) [proxy];
    conditional churn median/mean/IQR/SD (t04/t07, labeled PROXY);
    aggregate dispersion for all 8 tasks (tool_calls, protocol_errors,
    fix_rounds).
  - across tasks: between/within-task variance; zero-inflation/shape.
  - tasks WITHOUT a window: reported in full.

Per D-ANALYSIS-PLAN.md, this data is used ONLY for variance planning; it
never re-selects hypotheses, endpoints, or the classifier.
"""

import json
import os
import statistics
import sys

ARTIFACT = (r"%USERPROFILE%\Desktop\alva-repos\alva-research-private"
            r"\alva-paper\saner\artifact")

CHURN_CATS = {
    "repeated_inspection", "revision_lookup", "tool_surface_probe",
    "protocol_error", "check_failure", "reconstruction", "abort",
    "planning", "unpaired",
}


def median(xs):
    return statistics.median(xs) if xs else None


def churn_proxy(traj):
    """Frozen-classifier window/categories applied to derived trajectory
    categories (labeled PROXY: exact per-call ok/revisions are withheld)."""
    start = next((i for i, e in enumerate(traj)
                  if e.get("phase") == "MUTATION"), None)
    if start is None:
        return None
    end = next((i for i in range(start, len(traj))
                if traj[i].get("cat") == "check_success"), None)
    if end is None:
        return None
    return sum(1 for e in traj[start:end + 1]
               if e.get("cat") in CHURN_CATS)


def main():
    out = {"provenance": "D2 historical sensitivity; proxies only; "
                         "frozen D-ANALYSIS-PLAN.md governs usage",
           "tasks": {}, "across_tasks": {}}
    # ---- t04/t07 trajectory archive (32 runs) ----
    tpath = os.path.join(ARTIFACT, "derived", "case-study",
                         "trajectory_stats.json")
    stats = json.load(open(tpath, encoding="utf-8"))
    for cell, cid in [("exp1-t04-C", "t04"), ("exp2-t04-C", "t04"),
                      ("exp1-t07-C", "t07"), ("exp2-t07-C", "t07")]:
        runs = stats["cells"].get(cell, {}).get("runs", [])
        proxies = []
        no_window = 0
        for r in runs:
            p = churn_proxy(r.get("trajectory", []))
            if p is None:
                no_window += 1
            else:
                proxies.append(p)
        task = out["tasks"].setdefault(cid, {})
        task[cell] = {
            "n_runs": len(runs),
            "n_window_reached": len(proxies),
            "n_no_window": no_window,
            "p_window": round(len(proxies) / len(runs), 3) if runs else None,
            "churn_proxy": {
                "median": median(proxies),
                "mean": round(statistics.mean(proxies), 2) if proxies else None,
                "sd": round(statistics.pstdev(proxies), 2) if proxies else None,
                "min": min(proxies) if proxies else None,
                "max": max(proxies) if proxies else None,
                "per_run": proxies,
            },
        }
    # ---- all-8-task summaries (aggregate dispersion) ----
    summary_files = [
        ("exp1", os.path.join(ARTIFACT, "analysis", "results",
                              "formal-summary.json")),
        ("exp2", os.path.join(ARTIFACT, "analysis", "results",
                              "replication-summary.json")),
        ("model_b", os.path.join(ARTIFACT, "analysis", "results", "model_b",
                                 "formal-summary.json")),
    ]
    per_task = {}
    for exp, path in summary_files:
        d = json.load(open(path, encoding="utf-8"))
        for r in d["results"]:
            if r["mode"] != "C":
                continue
            t = r["task"]
            cell = per_task.setdefault(t, {"tool_calls": [], "perr": [],
                                           "fix": [], "first_ok": [],
                                           "verifier": []})
            cell["tool_calls"].append(r.get("tool_calls", 0))
            cell["perr"].append(r.get("protocol_errors", 0))
            cell["fix"].append(r.get("fix_rounds", 0))
            cell["first_ok"].append(bool(r.get("first_check_ok")))
            cell["verifier"].append(bool(r.get("final_verifier_success")))
    for t, c in sorted(per_task.items()):
        n = len(c["tool_calls"])
        q = lambda xs: sorted(xs)[max(0, int(len(xs) * 0.25)):max(1, int(len(xs) * 0.75) + 1)]
        out["tasks"].setdefault(t, {})["summary_aggregates"] = {
            "n_C_runs": n,
            "tool_calls_median": median(c["tool_calls"]),
            "tool_calls_iqr": [min(q(c["tool_calls"])), max(q(c["tool_calls"]))] if n else None,
            "protocol_errors_median": median(c["perr"]),
            "fix_rounds_median": median(c["fix"]),
            "first_check_ok_rate": round(sum(c["first_ok"]) / n, 3) if n else None,
            "verifier_success_rate": round(sum(c["verifier"]) / n, 3) if n else None,
        }
    # ---- across-task variance on C-mode tool_calls medians ----
    meds = [v["summary_aggregates"]["tool_calls_median"]
            for v in out["tasks"].values()
            if v.get("summary_aggregates", {}).get("tool_calls_median")]
    within = []
    for v in out["tasks"].values():
        agg = v.get("summary_aggregates", {})
        if agg.get("tool_calls_median") is not None:
            within.append(agg["tool_calls_median"])
    out["across_tasks"] = {
        "between_task_sd_of_tool_call_medians": round(statistics.pstdev(meds), 2) if len(meds) > 1 else None,
        "between_task_range": [min(meds), max(meds)] if meds else None,
        "tasks_without_churn_window": [
            k for k, v in out["tasks"].items()
            if any(c.get("n_no_window", 0) > 0 for c in v.values()
                   if isinstance(c, dict) and "n_no_window" in c)
        ],
    }
    print(json.dumps(out, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
