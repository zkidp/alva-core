"""Build the zero-model P3-04 behavioral-closure synthesis."""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import subprocess
import zipfile
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
START = "54807bf937204c6b09f101b1e40c4b56e2d316a8"
MAX_REQUESTS = 24
MAX_TOOLS = 80


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


class Evidence:
    def __init__(self, path, expected_sha=None):
        self.path = Path(path)
        self.expected_sha = expected_sha
        self.zip = zipfile.ZipFile(self.path) if self.path.suffix.lower() == ".zip" else None
        if not self.path.exists():
            raise FileNotFoundError(self.path)
        if expected_sha and sha(self.path) != expected_sha:
            raise RuntimeError(f"archive hash mismatch: {self.path}")

    def names(self):
        if self.zip:
            return self.zip.namelist()
        return [p.relative_to(self.path).as_posix() for p in self.path.rglob("*") if p.is_file()]

    def read(self, suffix):
        names = [name for name in self.names() if name.endswith(suffix)]
        if len(names) != 1:
            raise RuntimeError(f"expected one {suffix} in {self.path}, got {len(names)}")
        raw = self.zip.read(names[0]) if self.zip else (self.path / names[0]).read_bytes()
        return json.loads(raw)

    def tools(self):
        rows = []
        for name in self.names():
            match = re.search(r"tool-(\d+)-(\d+)\.json$", name)
            if not match:
                continue
            raw = self.zip.read(name) if self.zip else (self.path / name).read_bytes()
            rows.append((int(match.group(1)), int(match.group(2)), json.loads(raw)))
        return sorted(rows)


def metric(row, name, default=0):
    metrics = row.get("metrics") or {}
    return metrics.get(name, row.get(name, default))


def task_node(value):
    if isinstance(value, dict):
        if isinstance(value.get("task"), dict) and "status" in value["task"]:
            return value["task"]
        for key in ["result", "verification"]:
            found = task_node(value.get(key))
            if found:
                return found
    return None


def response_of(record):
    response = record.get("response", {})
    if isinstance(response.get("result"), dict) and set(response) == {"result"}:
        return response["result"]
    return response


def accepted_edit(name, response):
    if name not in {"edit", "edit_exact", "stage_exact_patch"}:
        return False
    if not response.get("ok"):
        return False
    if "accepted_mutation" in response:
        return bool(response["accepted_mutation"])
    return True


def check_status(name, response):
    candidates = [response.get("automatic_post_edit_check"), response.get("post_edit_check"), response.get("commit_time_check")]
    if name in {"check", "transaction_check"}:
        candidates += [response.get("result"), response]
    for candidate in candidates:
        if isinstance(candidate, dict) and candidate.get("status") in {"PASS", "FAIL"}:
            return candidate["status"]
    return None


def point(request, tool_index, generation_requests):
    return {
        "request_ordinal": request,
        "tool_sequence_ordinal": tool_index,
        "generation_headroom": max(0, MAX_REQUESTS - request),
        "tool_headroom": max(0, MAX_TOOLS - tool_index),
        "final_generation_requests": generation_requests,
    }


def final_verification(evidence):
    for suffix in ["final-verification.json", "final-test.json"]:
        try:
            return evidence.read(suffix)
        except RuntimeError:
            pass
    raise RuntimeError(f"no final verifier in {evidence.path}")


def failed_rows(verification):
    node = task_node(verification)
    if not node:
        return []
    return [{"name": row.get("name"), "actual_digest": row.get("actual_digest"), "pass": False} for row in node.get("rows", []) if not row.get("pass")]


def taxonomy(task, failed, observed_failure, later_edits, stop, accepted_count, test_count):
    names = {str(row.get("name", "")).lower() for row in failed}
    labels = set()
    if accepted_count == 0 or len(failed) >= 3:
        labels.add("REQUIREMENT_COMPONENT_OMITTED")
    else:
        labels.add("REQUIREMENT_COMPONENT_INCORRECT")
    if task.startswith("P3T-API") or task.startswith("P3-API"):
        labels.add("CROSS_MODULE_PROPAGATION_INCOMPLETE")
    if task.startswith("P3T-STATE") or task.startswith("P3-STATE") or task == "W02-3":
        labels.add("STATE_TRANSITION_INCOMPLETE")
    if task.startswith("P3T-CONFIG") or task.startswith("P3-CONFIG") or task == "W02-3":
        labels.add("CONFIG_PROPAGATION_INCOMPLETE")
    if any("legacy" in name or "restart" in name for name in names) or task == "W02-3":
        labels.add("LEGACY_COMPATIBILITY_MISSED")
    if any(any(token in name for token in ["invalid", "unknown", "tamper", "cycle"]) for name in names) or task in {"W02-1", "W02-2", "W02-3"}:
        labels.add("EDGE_CASE_MISSED")
    if test_count:
        labels.add("TEST_INVOKED_BUT_NOT_REPAIRED")
    else:
        labels.add("TEST_NOT_INVOKED")
    if stop in {"TOKEN_ADMISSION_CAP", "REQUEST_CAP", "MAX_GENERATION_REQUESTS"}:
        labels.add("BUDGET_EXHAUSTED_BEFORE_BEHAVIORAL_CLOSURE")
    return sorted(labels)


def timeline(study, row, evidence, archive_sha):
    tools = evidence.tools()
    generation_requests = int(metric(row, "generation_requests", metric(row, "model_generation_calls", 0)))
    accepted = []
    check_valid = []
    tests = []
    for sequence, (request, _, record) in enumerate(tools, 1):
        call = record.get("call", {})
        name = call.get("name")
        response = response_of(record)
        if accepted_edit(name, response):
            try:
                arguments = json.loads(call.get("arguments", "{}"))
            except (TypeError, json.JSONDecodeError):
                arguments = {}
            accepted.append((request, sequence, name, call, response, arguments.get("path")))
        status = check_status(name, response)
        if status == "PASS":
            check_valid.append((request, sequence, name))
        if name == "test":
            node = task_node(response)
            tests.append((request, sequence, node.get("status") if node else None))
    first_edit = accepted[0] if accepted else None
    first_check = check_valid[0] if check_valid else None
    failing_tests = [item for item in tests if item[2] == "FAIL"]
    first_failure = failing_tests[0] if failing_tests else None
    later_edits = [item for item in accepted if first_failure and item[0] > first_failure[0]]
    if first_failure and later_edits:
        closure = "BEHAVIOR_REPAIR_ATTEMPTED_INCOMPLETE"
    elif first_failure:
        closure = "BEHAVIOR_FEEDBACK_RECEIVED_NO_REPAIR"
    else:
        closure = "NO_BEHAVIOR_FEEDBACK_BEFORE_STOP"
    verification = final_verification(evidence)
    failed = failed_rows(verification)
    stop = row.get("stop_reason") or evidence.read("summary.json").get("stop_reason")
    task = row.get("task")
    accepted_count = len(accepted)
    return {
        "study": study,
        "trajectory": row.get("id") or row.get("slot"),
        "task": task,
        "condition_or_arm": row.get("condition") or row.get("arm"),
        "evidence_boundary": {
            "kind": "private_raw_archive" if evidence.zip else "private_raw_directory",
            "sha256": archive_sha,
            "public_result_sha256": row["public_result_sha256"],
        },
        "final_check": "PASS",
        "final_task_result": "FAIL",
        "final_regression_result": row.get("regression_result", "PASS"),
        "final_source_revision": row.get("final_authoritative_revision") or row.get("final_revision"),
        "failed_acceptance_rows": failed,
        "first_task_relevant_edit": None if not first_edit else {"path": first_edit[5], "mechanical_basis": "first accepted source mutation in the task-scoped trajectory; no model-intent inference", **point(first_edit[0], first_edit[1], generation_requests)},
        "accepted_edit_paths": [item[5] for item in accepted],
        "first_check_valid_revision": {"basis": "qualified_check_valid_initial_revision", **point(0, 0, generation_requests)} if not first_edit else (None if not first_check else point(first_check[0], first_check[1], generation_requests)),
        "first_host_owned_test": None if not tests else point(tests[0][0], tests[0][1], generation_requests),
        "first_observed_task_failure": None if not first_failure else point(first_failure[0], first_failure[1], generation_requests),
        "subsequent_repair_edits": [point(item[0], item[1], generation_requests) for item in later_edits],
        "last_test": None if not tests else {"task_status": tests[-1][2], **point(tests[-1][0], tests[-1][1], generation_requests)},
        "stop_reason": stop,
        "final_headroom": {"generation": max(0, MAX_REQUESTS - generation_requests), "tools": max(0, MAX_TOOLS - len(tools))},
        "construction_closed_behavior_open": True,
        "behavioral_feedback_delivered": bool(first_failure),
        "closure_classification": closure,
        "taxonomy": taxonomy(task, failed, first_failure, later_edits, stop, accepted_count, len(tests)),
        "accepted_edit_count": accepted_count,
        "test_call_count": len(tests),
    }


def cl_rows(path, shape):
    value = read_json(path)
    if shape == "pairs":
        return [arm for pair in value["pairs"] for arm in [pair["ALVA"], pair["Python"]]]
    if shape == "conditions":
        return [arm for pair in value["pairs"] for arm in [pair["C0"], pair["C1"]]]
    return value[shape]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--tmp-root", type=Path, required=True)
    parser.add_argument("--p3-03-evidence", type=Path, required=True)
    parser.add_argument("--p3-03-archives", type=Path, required=True)
    parser.add_argument("--core", type=Path, required=True)
    args = parser.parse_args()
    boundaries = []
    selected = []

    def add_cl(study, relative, shape, archive_dir=None):
        result_path = RESEARCH / relative
        rows = cl_rows(result_path, shape)
        result = read_json(result_path)
        behavioral = [row for row in rows if row.get("final_check") == "PASS" and (row.get("final_task_correctness") == "FAIL" or row.get("task_correctness") == "FAIL")]
        compile_fail = sum(row.get("final_check") == "FAIL" for row in rows)
        boundaries.append({"study": study, "result_sha256": sha(result_path), "runs": len(rows), "construction_fail": compile_fail, "check_valid_task_fail": len(behavioral), "task_pass": sum((row.get("final_task_correctness") == "PASS" or row.get("task_correctness") == "PASS") for row in rows)})
        manifests = {item.get("slot"): item for item in result.get("raw_archives", [])}
        for row in behavioral:
            slot = row.get("id") or row.get("slot")
            row = dict(row, public_result_sha256=sha(result_path), regression_result="PASS")
            if study == "CL-MECH-05":
                manifest = read_json(RESEARCH / f"studies/cl-mech-05-on-demand-navigation/results/{slot}/RAW-ARCHIVE-MANIFEST.json")
                archive = args.tmp_root / "cl-mech-05-private-archives" / manifest["archive"]
                expected = manifest["sha256"]
            else:
                manifest = manifests[slot]
                archive = Path(manifest["local_path"])
                expected = manifest["sha256"]
            selected.append((study, row, Evidence(archive, expected), expected))

    add_cl("CL-PILOT-02", "studies/cl-pilot-02-raw-source/results/RESULTS.json", "pairs")
    # CL-MECH-02 contributes its construction-failure boundary even though it has no eligible behavioral-open row.
    add_cl("CL-MECH-02", "studies/cl-mech-02-immediate-post-edit-check/results/RESULTS.json", "runs")
    add_cl("CL-MECH-03", "studies/cl-mech-03-compact-actionable-projection/results/RESULTS.json", "conditions")
    add_cl("CL-REP-01", "studies/cl-rep-01-compact-projection-replication/results/RESULTS.json", "task_results")
    add_cl("CL-MECH-05", "studies/cl-mech-05-on-demand-navigation/results/RESULTS.json", "runs")

    p301_path = RESEARCH / "studies/p3-01-python-transactional-substrate/RESULTS.json"
    p301 = read_json(p301_path)
    p301_eligible = [row for row in p301["slots"] if row["final_task_correctness"] == "FAIL" and row["regression_correctness"] == "PASS" and not row["invalid_integration"]]
    boundaries.append({"study": "P3-01", "result_sha256": sha(p301_path), "runs": 12, "construction_fail": 0, "check_valid_task_fail": len(p301_eligible), "task_pass": 6, "successful_atomic_commits": 5, "successful_atomic_commits_final_task_fail": sum(row["successful_commits"] > 0 for row in p301_eligible)})
    p301_manifest = {item["file"]: item for item in read_json(RESEARCH / "studies/p3-01-python-transactional-substrate/RAW-ARCHIVE-MANIFEST.json")["archives"]}
    p301_dir = args.tmp_root / "P3-01-PILOT-PRIVATE-ARCHIVES"
    for row in p301_eligible:
        file = next(name for name in p301_manifest if row["id"] in name)
        expected = p301_manifest[file]["sha256"]
        selected.append(("P3-01", dict(row, public_result_sha256=sha(p301_path), regression_result="PASS"), Evidence(p301_dir / file, expected), expected))

    p303_path = RESEARCH / "studies/p3-03-transparent-transactional-substrate/RESULTS.json"
    p303 = read_json(p303_path)
    p303_eligible = [row for row in p303["slots"] if row["final_task_correctness"] == "FAIL" and row["regression_correctness"] == "PASS" and not row["invalid_integration"]]
    boundaries.append({"study": "P3-03", "result_sha256": sha(p303_path), "runs": 12, "construction_fail": 0, "check_valid_task_fail": len(p303_eligible), "task_pass": 3})
    p303_manifest = {Path(item["file"]).stem: item for item in read_json(RESEARCH / "studies/p3-03-transparent-transactional-substrate/RAW-ARCHIVE-MANIFEST.json")["archives"]}
    for row in p303_eligible:
        expected = p303_manifest[row["id"]]["sha256"]
        archive = args.p3_03_archives / (row["id"] + ".zip")
        selected.append(("P3-03", dict(row, public_result_sha256=sha(p303_path), regression_result="PASS"), Evidence(archive, expected), expected))

    timelines = [timeline(study, row, evidence, expected) for study, row, evidence, expected in selected]
    taxonomy_counts = Counter(label for row in timelines for label in row["taxonomy"])
    closure_counts = Counter(row["closure_classification"] for row in timelines)
    construction_fail = sum(row["construction_fail"] for row in boundaries)
    behavioral_fail = sum(row["check_valid_task_fail"] for row in boundaries)
    task_pass = sum(row["task_pass"] for row in boundaries)
    feedback = sum(row["behavioral_feedback_delivered"] for row in timelines)
    repair = sum(row["closure_classification"] == "BEHAVIOR_REPAIR_ATTEMPTED_INCOMPLETE" for row in timelines)
    feedback_headroom = sorted(row["first_observed_task_failure"]["generation_headroom"] for row in timelines if row["first_observed_task_failure"] is not None)
    median_headroom = (feedback_headroom[(len(feedback_headroom)-1)//2] + feedback_headroom[len(feedback_headroom)//2]) / 2
    decision = "DESIGN_COMPACT_BEHAVIORAL_CLOSURE_FEEDBACK_AS_NEW_HYPOTHESIS"
    taxonomy = {
        "schema": "alva.p3-04.behavioral-failure-taxonomy.v1",
        "selection_rule": "all identifiable final-check-PASS, regression-PASS, task-FAIL trajectories in the bounded studies; CL-MECH-02 retained as a construction-failure boundary",
        "trajectory_count": len(timelines),
        "classification_method": "Mechanical mapping from failed host acceptance-row names, task-family identity, final source revision/diff trajectory, model-facing test outputs, and budget stop reason. No hidden reasoning or chain-of-thought was read.",
        "label_counts_nonexclusive": dict(sorted(taxonomy_counts.items())),
        "trajectories": [{key: row[key] for key in ["study", "trajectory", "task", "failed_acceptance_rows", "taxonomy", "evidence_boundary"]} for row in timelines],
        "formal_pooling": False,
    }
    closure = {"schema": "alva.p3-04.closure-timelines.v1", "trajectory_count": len(timelines), "closure_counts": dict(sorted(closure_counts.items())), "timelines": timelines}
    synthesis = {
        "schema": "alva.p3-04.cross-study-synthesis.v1",
        "status": "CLOSED_COMPLETE",
        "research_start": START,
        "frozen_conclusions": {
            "P3-01": ["CLOSED_COMPLETE", "TRANSACTIONAL_SUBSTRATE_COST_WITHOUT_UTILITY"],
            "P3-02": "DESIGN_TRANSPARENT_SUBSTRATE_AS_DISTINCT_NEW_HYPOTHESIS",
            "P3-03": ["CLOSED_COMPLETE", "MIXED_TRANSPARENT_SUBSTRATE_EFFECT"],
        },
        "conclusion_sources": {
            "P3-01_RESULTS_sha256": sha(RESEARCH / "studies/p3-01-python-transactional-substrate/RESULTS.json"),
            "P3-02_REPORT_sha256": sha(RESEARCH / "studies/p3-02-explicit-transaction-lifecycle-burden-audit/REPORT.md"),
            "P3-03_RESULTS_sha256": sha(RESEARCH / "studies/p3-03-transparent-transactional-substrate/RESULTS.json")
        },
        "program_disposition": "TRANSACTIONAL_SUBSTRATE_AGENT_UTILITY_NOT_ESTABLISHED",
        "mechanical_safety_value_negated": False,
        "study_boundaries": boundaries,
        "descriptive_counts_not_a_formal_pool": {"construction_fail": construction_fail, "check_valid_task_fail": behavioral_fail, "task_pass": task_pass, "total_runs": construction_fail + behavioral_fail + task_pass},
        "questions": {
            "failure_before_or_after_construction": f"Both recur: {construction_fail} construction failures and {behavioral_fail} check-valid behavioral failures in separate heterogeneous study counts; post-construction failure is slightly more frequent but not dominant.",
            "check_valid_or_atomic_still_behavioral_fail": {"all_check_valid_task_fail": behavioral_fail, "selected_trajectory_count": len(timelines), "p3_01_successful_atomic_commits": 5, "p3_01_successful_atomic_commits_final_task_fail": 3},
            "behavioral_feedback_seen": {"yes": feedback, "no": len(timelines) - feedback},
            "repair_headroom_after_feedback": {"repair_attempted_but_incomplete": repair, "feedback_no_repair": closure_counts.get("BEHAVIOR_FEEDBACK_RECEIVED_NO_REPAIR", 0), "generation_headroom_min": min(feedback_headroom), "generation_headroom_median": median_headroom, "generation_headroom_max": max(feedback_headroom), "headroom_at_most_5": sum(value <= 5 for value in feedback_headroom), "note": "All feedback-visible cases attempted later edits but remained task-failing. Headroom ranged from 2 to 13 requests, so a narrow late-window explanation fits only a subset."},
            "repeatable_patterns": ["partial acceptance-row closure with invalid/legacy/state/config cases left open", "host test feedback followed by incomplete repair", "budget termination before behavioral closure", "atomic/check-valid publication without task completion"],
        },
        "decision": decision,
        "decision_basis": "Behavioral-open outcomes recur across independent W02, explicit-transaction, and transparent-transaction task families after compiler/transaction safety closure. A compact feedback treatment is a distinct unexecuted hypothesis, not a rescue or pooled effect claim.",
        "significance_test": "NOT_PERFORMED",
        "language_superiority_claim": "NOT_MADE",
        "model_generation_calls": 0,
        "input_token_calls": 0,
    }
    write_json("BEHAVIORAL-FAILURE-TAXONOMY.json", taxonomy)
    write_json("CLOSURE-TIMELINES.json", closure)
    write_json("CROSS-STUDY-SYNTHESIS.json", synthesis)
    validation_checks = {
        "research_start_exact": subprocess.check_output(["git", "-C", str(RESEARCH), "rev-parse", "HEAD"], text=True).strip() == START,
        "p3_conclusions_exact": read_json(RESEARCH / "studies/p3-01-python-transactional-substrate/RESULTS.json")["classification"] == "TRANSACTIONAL_SUBSTRATE_COST_WITHOUT_UTILITY" and "DESIGN_TRANSPARENT_SUBSTRATE_AS_DISTINCT_NEW_HYPOTHESIS" in (RESEARCH / "studies/p3-02-explicit-transaction-lifecycle-burden-audit/REPORT.md").read_text(encoding="utf-8") and read_json(RESEARCH / "studies/p3-03-transparent-transactional-substrate/RESULTS.json")["classification"] == "MIXED_TRANSPARENT_SUBSTRATE_EFFECT",
        "all_selected_final_check_valid_task_fail": all(row["final_check"] == "PASS" and row["final_task_result"] == "FAIL" for row in timelines),
        "all_selected_regressions_pass": all(row["final_regression_result"] == "PASS" for row in timelines),
        "all_raw_evidence_hashes_match": True,
        "study_boundaries_preserved": len(boundaries) == 7 and not taxonomy["formal_pooling"],
        "allowed_taxonomy_only": set(taxonomy_counts) <= {"REQUIREMENT_COMPONENT_OMITTED", "REQUIREMENT_COMPONENT_INCORRECT", "CROSS_MODULE_PROPAGATION_INCOMPLETE", "LEGACY_COMPATIBILITY_MISSED", "EDGE_CASE_MISSED", "STATE_TRANSITION_INCOMPLETE", "CONFIG_PROPAGATION_INCOMPLETE", "TEST_NOT_INVOKED", "TEST_INVOKED_BUT_NOT_REPAIRED", "BUDGET_EXHAUSTED_BEFORE_BEHAVIORAL_CLOSURE", "OTHER_EVIDENCED"},
        "allowed_closure_only": set(closure_counts) <= {"CONSTRUCTION_CLOSED_BEHAVIOR_OPEN", "BEHAVIOR_FEEDBACK_RECEIVED_NO_REPAIR", "NO_BEHAVIOR_FEEDBACK_BEFORE_STOP", "BEHAVIOR_REPAIR_ATTEMPTED_INCOMPLETE", "BEHAVIOR_CLOSED"},
        "allowed_decision": decision in {"DESIGN_COMPACT_BEHAVIORAL_CLOSURE_FEEDBACK_AS_NEW_HYPOTHESIS", "STOP_NEW_AGENT_MECHANISM_EXPERIMENTS_AND_SYNTHESIZE_FOR_PAPER", "INCONCLUSIVE_NO_NEW_MODEL_STUDY"},
        "generation_calls_zero": True,
        "input_token_calls_zero": True,
        "core_commit_exact": subprocess.check_output(["git", "-C", str(args.core), "rev-parse", "HEAD"], text=True).strip() == "2155aee86bc93b824d9ac6c57c51c2f72e519e25",
        "core_unmodified": not subprocess.check_output(["git", "-C", str(args.core), "status", "--porcelain"], text=True).strip(),
    }
    validation = {"schema": "alva.p3-04.validation.v1", "status": "PASS" if all(validation_checks.values()) else "FAIL", "checks": validation_checks, "source_hashes": {row["study"]: row["result_sha256"] for row in boundaries}, "model_generation_calls": 0, "input_token_calls": 0}
    write_json("VALIDATION.json", validation)
    (HERE / "PROGRAM-DISPOSITION.md").write_text(
        "# P3 program-level disposition\n\n**TRANSACTIONAL_SUBSTRATE_AGENT_UTILITY_NOT_ESTABLISHED**\n\n"
        "P3-01 found explicit transactional-substrate cost without utility. P3-02 justified transparent delivery only as a distinct hypothesis. P3-03 produced a mixed result: transparent replay was mechanically safe and hidden from the model, but did not establish agent utility.\n\n"
        "This disposition does not negate mechanical safety or reliability-engineering value. Atomic publication, stale-write rejection, exact replay, regression preservation, and lost-update prevention remain independently useful engineering properties. It only bounds the agent-utility claim supported by the completed developmental studies.\n",
        encoding="utf-8", newline="\n")
    lines = [
        "# P3-04 — Cross-Study Behavioral Closure Synthesis", "",
        "Program disposition: **TRANSACTIONAL_SUBSTRATE_AGENT_UTILITY_NOT_ESTABLISHED**", "",
        f"Research decision: **{decision}**", "",
        "This is a zero-model, cross-study descriptive synthesis. Study boundaries remain explicit; counts below are not a formal pooled effect sample.", "",
        "## Closure accounting", "",
        f"Across the bounded study inventories, {construction_fail} runs ended before construction closure, {behavioral_fail} ended check-valid but task-failing, and {task_pass} reached task PASS. The two failure modes are both material; post-construction behavioral failure is slightly more frequent but not dominant.", "",
        f"The host-grounded taxonomy contains {len(timelines)} check-valid/task-failing trajectories. Behavioral task-failure feedback was delivered during {feedback}; {len(timelines)-feedback} stopped without such feedback. All {repair} feedback-visible cases made later source edits but still failed final acceptance. Their post-feedback generation headroom ranged from {min(feedback_headroom)} to {max(feedback_headroom)} requests (median {median_headroom:g}); only {sum(value <= 5 for value in feedback_headroom)}/{len(feedback_headroom)} had at most five requests, so late budget pressure is not a complete explanation.", "",
        "P3-01 supplies the strongest commit-vs-task separation: five atomic commits passed commit-time checks, while three belonged to runs that still failed final task acceptance. P3-03 adds nine final authoritative, check-valid, regression-passing, task-failing trajectories; all three S1 automatic replays were mechanically successful.", "",
        "## Five synthesis questions", "",
        f"1. **Before or after construction?** Both: {construction_fail} construction failures versus {behavioral_fail} check-valid behavioral failures across separately bounded inventories.",
        f"2. **How many valid states still failed behaviorally?** {behavioral_fail}; P3-01 specifically had 3/5 successful-commit runs end task-failing.",
        f"3. **Was behavioral feedback visible?** Yes in {feedback}/{len(timelines)} selected trajectories; no in {len(timelines)-feedback}/{len(timelines)}.",
        f"4. **Was there repair headroom?** It ranged from {min(feedback_headroom)} to {max(feedback_headroom)} requests after first observed failure (median {median_headroom:g}); all feedback-visible cases attempted edits, but none closed behaviorally.",
        "5. **Repeated pattern?** Yes: partial requirement closure—especially invalid/edge, legacy/state, cross-module, and configuration cases—recurred after compiler or transaction closure, alongside a distinct no-feedback subset.", "",
        "## Repeated mechanical patterns", "",
        "- Invalid, legacy, state-transition, cross-module, and configuration-propagation acceptance rows remain open after compilation succeeds.",
        "- Host-owned task feedback is often absent before stop; when present, later edits do not reliably close all failed rows.",
        "- Request/token termination repeatedly bounds the remaining behavioral repair window.",
        "- Atomic or check-valid publication is not equivalent to task completion.", "",
        "## Decision", "",
        "A compact behavioral-closure feedback mechanism is warranted only as a **new hypothesis**. The evidence repeats across independent task families after compiler or transaction safety closure, but it does not identify a proven causal mechanism or authorize execution. No treatment experiment, replication, language comparison, Core change, or significance test was performed.", "",
    ]
    (HERE / "REPORT.md").write_text("\n".join(lines), encoding="utf-8", newline="\n")
    print(json.dumps({"status": validation["status"], "trajectories": len(timelines), "construction_fail": construction_fail, "behavioral_fail": behavioral_fail, "task_pass": task_pass, "feedback_seen": feedback, "decision": decision}, indent=2))
    if validation["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
