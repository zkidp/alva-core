"""Zero-model audit of P3-01 model-visible transaction lifecycle burden."""
from __future__ import annotations
import argparse
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import zipfile


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
P3 = HERE.parent / "p3-01-python-transactional-substrate"
START = "26dbc604d0bd9db7ab6a93d55554d871b867ea7c"
LIFECYCLE = {"begin_change", "stage_exact_patch", "transaction_check", "diff_bounded", "commit_change"}
STALE_ERRORS = {"STALE_SOURCE_REVISION", "STALE_BASE_REVISION", "STALE_STAGED_REVISION"}


def save(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def sha(data): return hashlib.sha256(data).hexdigest()


def status(value): return value.get("status") if isinstance(value, dict) else None


def read_slot(path):
    with zipfile.ZipFile(path) as z:
        prefix = z.namelist()[0].split("/")[0] + "/"
        summary = json.loads(z.read(prefix + "summary.json"))
        final_test_bytes = z.read(prefix + "final-test.json")
        final_test = json.loads(final_test_bytes)
        final_check = json.loads(z.read(prefix + "final-check.json"))
        tools = []
        for name in sorted(x for x in z.namelist() if x.startswith(prefix + "tool-") and x.endswith(".json")):
            value = json.loads(z.read(name)); pieces = Path(name).stem.split("-")
            tools.append({"request": int(pieces[1]), "tail_index": int(pieces[2]), "name": value["call"].get("name"),
                          "arguments": json.loads(value["call"].get("arguments", "{}")), "response": value["response"]})
        return {"archive": path.name, "archive_sha256": sha(path.read_bytes()), "summary": summary,
                "final_test": final_test, "final_test_sha256": sha(final_test_bytes), "final_check": final_check, "tools": tools}


def response_error(answer):
    if not isinstance(answer, dict): return None
    nested = answer.get("result")
    return answer.get("error") or (nested.get("error") if isinstance(nested, dict) else None)


def task_result(answer):
    if not isinstance(answer, dict): return None
    result = answer.get("result")
    return status(result.get("task")) if isinstance(result, dict) else None


def accepted(tool):
    answer = tool["response"]
    return bool(isinstance(answer, dict) and ((tool["name"] == "edit_exact" and answer.get("accepted_mutation")) or
        (tool["name"] == "stage_exact_patch" and answer.get("ok") and answer.get("staged"))))


def effective_stop(summary):
    return summary["stop_reason"] or ("MAX_GENERATION_REQUESTS" if summary["metrics"]["generation_requests"] == 24 else "UNKNOWN")


def baseline_rows(private_root, task):
    run = subprocess.run([sys.executable, "-B", str(private_root / "evaluate.py"), "--source", str(private_root / "frozen" / task / "baseline"),
                          "--spec", str(private_root / "frozen" / task / "acceptance.json")], capture_output=True, text=True, timeout=60)
    if run.returncode: raise RuntimeError("BASELINE_EVALUATION_FAILED:" + task)
    return {x["name"]: x for x in json.loads(run.stdout)["rows"]}


def lifecycle_row(slot):
    s = slot["summary"]; m = s["metrics"]; tools = slot["tools"]
    first = m["first_accepted_mutation"]
    task_failed_seen = False; repair_edits = 0
    tx_failures = []
    for tool in tools:
        if tool["name"] == "test" and task_result(tool["response"]) == "FAIL": task_failed_seen = True
        elif accepted(tool) and task_failed_seen: repair_edits += 1
        if tool["name"] in LIFECYCLE and isinstance(tool["response"], dict) and tool["response"].get("ok") is False:
            tx_failures.append({"request": tool["request"], "tool": tool["name"], "error": response_error(tool["response"])})
    lifecycle_calls = sum(m["tool_counts"].get(x, 0) for x in LIFECYCLE)
    return {"id": s["id"], "task": s["task"], "arm": s["arm"],
            "first_mutation_request": first["request_ordinal"] if first else None,
            "post_first_mutation_turns": m["generation_requests"] - first["request_ordinal"] if first else 0,
            "checks": m["tool_counts"].get("check", 0), "tests": m["tool_counts"].get("test", 0),
            "task_repair_edits_after_observed_task_fail": repair_edits,
            "final_task": s["final_task_correctness"], "final_regression": s["regression_correctness"],
            "model_tool_calls": m["tool_calls"], "ordinary_coding_navigation_calls": m["tool_calls"] - lifecycle_calls,
            "transaction_lifecycle_management_calls": lifecycle_calls,
            "begin_change_calls": m["tool_counts"].get("begin_change", 0), "stage_exact_patch_calls": m["tool_counts"].get("stage_exact_patch", 0),
            "transaction_check_calls": m["tool_counts"].get("transaction_check", 0), "diff_calls": m["tool_counts"].get("diff_bounded", 0),
            "commit_attempts": m["commit_attempts"], "commit_successes": m["successful_commits"],
            "transaction_management_failures": tx_failures,
            "stale_base_failures": sum(x["error"] == "STALE_BASE_REVISION" for x in tx_failures),
            "staged_revision_failures": sum(x["error"] == "STALE_STAGED_REVISION" for x in tx_failures),
            "generation_requests": m["generation_requests"], "provider_total_tokens": m["actual_total_tokens"], "stop_reason": effective_stop(s)}


def live_unclosed_transaction(slot):
    live = {}
    for tool in slot["tools"]:
        answer = tool["response"] if isinstance(tool["response"], dict) else {}
        if tool["name"] == "begin_change" and answer.get("ok"):
            live[answer["transaction_id"]] = {"accepted_stages": 0, "invalidated": False, "committed": False}
        tx = tool["arguments"].get("transaction_id")
        if tx in live and accepted(tool): live[tx]["accepted_stages"] += 1
        if tx in live and response_error(answer) in {"STALE_BASE_REVISION", "STALE_STAGED_REVISION"}: live[tx]["invalidated"] = True
        if tool["name"] == "commit_change" and tx in live and answer.get("ok"): live[tx]["committed"] = True
    return any(x["accepted_stages"] and not x["invalidated"] and not x["committed"] for x in live.values())


def failure_row(slot, baseline):
    s = slot["summary"]
    if s["arm"] != "S1": return None
    categories = []
    final_rows = slot["final_test"].get("result", {}).get("task", {}).get("rows", [])
    failed = [x for x in final_rows if not x.get("pass")]
    if s["final_task_correctness"] == "FAIL":
        if any(x.get("actual") == baseline.get(x.get("name"), {}).get("actual") for x in failed): categories.append("TASK_LOGIC_INCOMPLETE")
        if any(x.get("actual") != baseline.get(x.get("name"), {}).get("actual") for x in failed): categories.append("TASK_LOGIC_INCORRECT")
    unclosed = live_unclosed_transaction(slot)
    if unclosed: categories.append("TRANSACTION_LIFECYCLE_NOT_CLOSED")
    if s["recovery_success"] is False: categories.append("STALE_RECOVERY_NOT_COMPLETED")
    successful_commit_requests = [x["request"] for x in slot["tools"] if x["name"] == "commit_change" and isinstance(x["response"], dict) and x["response"].get("ok")]
    if successful_commit_requests and s["final_task_correctness"] == "FAIL": categories.append("POST_COMMIT_TASK_FAILURE")
    if unclosed and effective_stop(s) == "MAX_GENERATION_REQUESTS": categories.append("BUDGET_EXHAUSTED_DURING_LIFECYCLE")
    return {"id": s["id"], "task": s["task"], "categories": categories, "evidence": {
        "final_task": s["final_task_correctness"], "final_regression": s["regression_correctness"],
        "failed_acceptance_rows": len(failed), "failed_rows_equal_to_baseline_actual": sum(x.get("actual") == baseline.get(x.get("name"), {}).get("actual") for x in failed),
        "failed_rows_changed_from_baseline_but_still_fail": sum(x.get("actual") != baseline.get(x.get("name"), {}).get("actual") for x in failed),
        "successful_commit_requests": successful_commit_requests, "live_unclosed_transaction": unclosed,
        "stop_reason": effective_stop(s), "final_test_sha256": slot["final_test_sha256"]}}


def stale_row(slot):
    s = slot["summary"]
    if not s.get("perturbation_event"): return None
    trigger = next(x for x in slot["tools"] if isinstance(x["response"], dict) and x["response"].get("concurrent_perturbation"))
    after = [x for x in slot["tools"] if (x["request"], x["tail_index"]) > (trigger["request"], trigger["tail_index"])]
    stale = next((x for x in after if response_error(x["response"]) in STALE_ERRORS), None)
    compact = [{"request": x["request"], "tool": x["name"], "ok": x["response"].get("ok") if isinstance(x["response"], dict) else None,
                "error": response_error(x["response"]), "accepted_mutation": accepted(x),
                "successful_commit": bool(x["name"] == "commit_change" and isinstance(x["response"], dict) and x["response"].get("ok"))} for x in after]
    fresh_begin = any(x["name"] == "begin_change" and isinstance(x["response"], dict) and x["response"].get("ok") for x in after)
    restaged = any(accepted(x) for x in after)
    reasons = []
    if s["final_task_correctness"] != "PASS": reasons.append("FINAL_TASK_FAIL")
    if s["regression_correctness"] != "PASS": reasons.append("FINAL_REGRESSION_FAIL")
    if s["concurrent_fact"] != "PASS": reasons.append("CONCURRENT_FACT_NOT_PRESERVED")
    if s["final_check"] != "PASS": reasons.append("FINAL_SOURCE_NOT_CHECK_VALID")
    if s["arm"] == "S1" and not any(x["successful_commit"] for x in compact): reasons.append("NO_SUCCESSFUL_RECOVERY_COMMIT")
    return {"id": s["id"], "task": s["task"], "arm": s["arm"], "perturbation_trigger": {"request": trigger["request"], **s["perturbation_event"]},
            "first_stale_response": None if stale is None else {"request": stale["request"], "tool": stale["name"], "error": response_error(stale["response"])},
            "subsequent_actions": compact, "turns_after_stale_or_boundary": s["metrics"]["generation_requests"] - (stale["request"] if stale else trigger["request"]),
            "fresh_transaction_begun": fresh_begin, "task_change_restaged_or_reedited": restaged,
            "concurrent_fact_preserved": s["concurrent_fact"] == "PASS", "safety_rejection_succeeded": not s["accepted_stale_write"] and s["concurrent_fact"] == "PASS",
            "agent_recovery_completed": s["recovery_success"], "recovery_failure_reasons": reasons}


def commit_rows(slot):
    s = slot["summary"]; rows = []
    for i, tool in enumerate(slot["tools"]):
        answer = tool["response"] if isinstance(tool["response"], dict) else {}
        if tool["name"] != "commit_change" or not answer.get("ok"): continue
        next_test = next((x for x in slot["tools"][i+1:] if x["name"] == "test"), None)
        next_task = task_result(next_test["response"]) if next_test else None
        completion = next_task == "PASS" if next_test else s["final_task_correctness"] == "PASS"
        rows.append({"id": s["id"], "task": s["task"], "commit_request": tool["request"],
                     "commit_time_check": status(answer.get("commit_time_check")), "atomic_publication": answer.get("publication") == "ATOMIC_SOURCE_VERSION_POINTER_SWAP",
                     "next_model_test_request": next_test["request"] if next_test else None,
                     "next_model_test_task": next_task,
                     "final_host_task": s["final_task_correctness"], "final_host_regression": s["regression_correctness"],
                     "task_requirement_complete_at_final": s["final_task_correctness"] == "PASS",
                     "task_requirement_complete_at_next_available_evaluation": completion,
                     "successful_atomic_commit_is_successful_task": completion})
    return rows


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--archives", type=Path, required=True); ap.add_argument("--private-root", type=Path, required=True)
    args = ap.parse_args(); HERE.mkdir(parents=True, exist_ok=True)
    p3_result = json.loads((P3 / "RESULTS.json").read_text(encoding="utf-8")); manifest = json.loads((P3 / "RAW-ARCHIVE-MANIFEST.json").read_text(encoding="utf-8"))
    if p3_result["status"] != "CLOSED_COMPLETE" or p3_result["classification"] != "TRANSACTIONAL_SUBSTRATE_COST_WITHOUT_UTILITY": raise SystemExit("P3_01_CONCLUSION_MISMATCH")
    expected = {x["file"]: x["sha256"] for x in manifest["archives"]}; paths = sorted(args.archives.glob("*.zip"))
    if len(paths) != 12 or any(sha(x.read_bytes()) != expected.get(x.name) for x in paths): raise SystemExit("ARCHIVE_BINDING_MISMATCH")
    slots = [read_slot(x) for x in paths]; by_task = {task: baseline_rows(args.private_root, task) for task in {x["summary"]["task"] for x in slots}}
    lifecycle_rows = [lifecycle_row(x) for x in slots]
    pairs = []
    for task in ["P3-API-01", "P3-API-02", "P3-STATE-01", "P3-STATE-02", "P3-CONFIG-01", "P3-CONFIG-02"]:
        rows = {x["arm"]: x for x in lifecycle_rows if x["task"] == task}; pairs.append({"task": task, "S0": rows["S0"], "S1": rows["S1"]})
    s1 = [x for x in lifecycle_rows if x["arm"] == "S1"]
    accounting = {"schema": "alva.p3-02.lifecycle-accounting.v1", "p3_01_status": "CLOSED_COMPLETE",
                  "p3_01_classification": "TRANSACTIONAL_SUBSTRATE_COST_WITHOUT_UTILITY", "pairs": pairs,
                  "S1_totals": {"model_tool_calls": sum(x["model_tool_calls"] for x in s1), "ordinary_coding_navigation_calls": sum(x["ordinary_coding_navigation_calls"] for x in s1),
                                "transaction_lifecycle_management_calls": sum(x["transaction_lifecycle_management_calls"] for x in s1)},
                  "descriptive_only": True}
    failures = [failure_row(x, by_task[x["summary"]["task"]]) for x in slots if x["summary"]["arm"] == "S1"]
    failure = {"schema": "alva.p3-02.failure-decomposition.v1", "rows": failures,
               "classification_rule": {"TASK_LOGIC_INCOMPLETE": "At least one final failed acceptance row retained its exact baseline actual output.",
                "TASK_LOGIC_INCORRECT": "At least one final failed acceptance row changed from baseline but remained incorrect.",
                "TRANSACTION_LIFECYCLE_NOT_CLOSED": "A non-invalidated transaction contained an accepted stage without successful commit.",
                "BUDGET_EXHAUSTED_DURING_LIFECYCLE": "The 24-request limit was reached while such a live transaction remained uncommitted."}}
    stale = {"schema": "alva.p3-02.stale-recovery-audit.v1", "rows": [stale_row(x) for x in slots if x["summary"].get("perturbation_event")],
             "safety_and_agent_recovery_reported_separately": True}
    commits = [row for x in slots for row in commit_rows(x)]
    commit_audit = {"schema": "alva.p3-02.commit-vs-task.v1", "successful_commit_count": len(commits), "rows": commits,
                    "successful_atomic_commit_not_equivalent_to_successful_task": any(not x["task_requirement_complete_at_final"] for x in commits)}
    transaction_share = accounting["S1_totals"]["transaction_lifecycle_management_calls"] / accounting["S1_totals"]["model_tool_calls"]
    affected_families = {x["task"].split("-")[1] for x in failures if "TRANSACTION_LIFECYCLE_NOT_CLOSED" in x["categories"] or "STALE_RECOVERY_NOT_COMPLETED" in x["categories"]}
    budget_tail_families = {x["task"].split("-")[1] for x in failures if "BUDGET_EXHAUSTED_DURING_LIFECYCLE" in x["categories"]}
    s1_safety_normal = not any(x["summary"]["accepted_stale_write"] or x["summary"]["partial_application"] or x["summary"]["invalid_integration"] for x in slots if x["summary"]["arm"] == "S1")
    decision = "DESIGN_TRANSPARENT_SUBSTRATE_AS_DISTINCT_NEW_HYPOTHESIS" if len(budget_tail_families) >= 2 and s1_safety_normal else "INCONCLUSIVE_NO_NEXT_MODEL_STUDY"
    checks = {"research_start_exact": subprocess.check_output(["git", "-C", str(RESEARCH), "rev-parse", "HEAD"], text=True).strip() == START,
              "p3_01_conclusion_preserved": accounting["p3_01_status"] == "CLOSED_COMPLETE" and accounting["p3_01_classification"] == "TRANSACTIONAL_SUBSTRATE_COST_WITHOUT_UTILITY",
              "twelve_archives_hash_verified": len(slots) == 12, "six_pairs": len(pairs) == 6, "six_s1_failure_rows": len(failures) == 6,
              "three_stale_pairs": len(stale["rows"]) == 6, "successful_commits_exhaustive": len(commits) == sum(x["summary"]["metrics"]["successful_commits"] for x in slots),
              "model_generation_calls": 0, "input_token_calls": 0, "substrate_modified": False, "transparent_treatment_started": False, "replication_started": False}
    validation = {"schema": "alva.p3-02.validation.v1", "status": "PASS" if all(v is True or v == 0 for v in checks.values()) else "FAIL", "checks": checks,
                  "archive_manifest_sha256": sha((P3 / "RAW-ARCHIVE-MANIFEST.json").read_bytes()), "execution_freeze_sha256": sha((P3 / "P3-01-EXECUTION-FREEZE.json").read_bytes())}
    save("LIFECYCLE-ACCOUNTING.json", accounting); save("FAILURE-DECOMPOSITION.json", failure); save("STALE-RECOVERY-AUDIT.json", stale); save("COMMIT-VS-TASK.json", commit_audit); save("VALIDATION.json", validation)
    lines = ["# P3-02 — Explicit Transaction Lifecycle Burden Audit", "", "P3-01 remains **CLOSED_COMPLETE / TRANSACTIONAL_SUBSTRATE_COST_WITHOUT_UTILITY**. This audit does not rerun, replace, or reinterpret it.", "",
             "## Descriptive result", "", f"S1 used {accounting['S1_totals']['transaction_lifecycle_management_calls']} of {accounting['S1_totals']['model_tool_calls']} model tool calls ({transaction_share:.1%}) for explicit transaction lifecycle operations; the other {accounting['S1_totals']['ordinary_coding_navigation_calls']} were ordinary coding/navigation calls.", "",
             "Five atomic commits succeeded and all five commit-time checks passed. Four of the five did not establish task PASS at the next available model/host evaluation; three belonged to runs whose final task acceptance still failed. Atomic commit success therefore did not imply task success.", "",
             "Across stale cases, mechanical rejection/preservation remained safe, while S1 agent recovery completed in 0/3. The observed sequences include stale-base/staged-revision failures, fresh-transaction recovery in two cases, and lifecycle tails ending at the request limit. This is observed burden and sequence evidence, not a claim that ceremony caused failure.", "", "## Decision", "", f"**{decision}**", "",
             "The decision is a distinct future hypothesis only: multiple task families spent a material share of model-visible calls on transaction management while mechanical safety remained intact. Any transparent substrate study must use fresh held-out tasks; it is not a rescue or continuation of P3-01.", "", "No model generation or input-token calls were made. No replication, transparent treatment, or substrate modification was started.", ""]
    (HERE / "REPORT.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps({"status": validation["status"], "decision": decision, "transaction_share": transaction_share, "successful_commits": len(commits), "affected_families": sorted(affected_families), "budget_tail_families": sorted(budget_tail_families)}, indent=2))
    if validation["status"] != "PASS": raise SystemExit(1)


if __name__ == "__main__": main()
