from __future__ import annotations

import ast
import hashlib
import json
import shutil
import statistics
import subprocess
import tempfile
from pathlib import Path


HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
NEXT04 = REPO / "studies" / "alva-next-04-diverse-signature-generator-v2"
NEXT05 = REPO / "studies" / "alva-next-05-balanced-low-signature-difficulty"
PRIVATE = REPO.parent / "_private" / "alva-next-05"


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def save(name: str, value) -> None:
    (HERE / name).write_text(
        json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n"
    )


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def structure(root: Path) -> dict:
    functions: dict[str, int] = {}
    calls: list[tuple[str, str, int]] = []
    try:
        for path in sorted(root.glob("*.py")):
            tree = ast.parse(path.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    functions[f"{path.name}:{node.name}"] = len(node.args.args)
                if isinstance(node, ast.Call):
                    if isinstance(node.func, ast.Name):
                        name = node.func.id
                    elif isinstance(node.func, ast.Attribute):
                        name = node.func.attr
                    else:
                        name = "<other>"
                    if name in ("render", "public_render", "run_all") or name.startswith("step_"):
                        calls.append((path.name, name, len(node.args)))
    except SyntaxError:
        return {"parse_ok": False, "functions": {}, "calls": []}
    return {"parse_ok": True, "functions": functions, "calls": sorted(calls)}


def mechanical(root: Path, reference: Path) -> dict:
    actual, wanted = structure(root), structure(reference)
    if not actual["parse_ok"]:
        return {"complete": False, "family": "PARSER", "missing": ["parse"]}
    missing: list[str] = []
    for key, value in wanted["functions"].items():
        if actual["functions"].get(key) != value:
            missing.append("signature:" + key)
    actual_calls = set(actual["calls"])
    for row in wanted["calls"]:
        if row not in actual_calls:
            missing.append("call:" + ":".join(map(str, row)))
    return {
        "complete": not missing,
        "family": None if not missing else "SIGNATURE_OR_CALL_PROPAGATION",
        "missing": missing,
    }


class RemoveMechanicalShape(ast.NodeTransformer):
    """Remove signature/call-argument shape so remaining AST changes are semantic."""

    def visit_FunctionDef(self, node):  # noqa: N802
        node = self.generic_visit(node)
        node.args = ast.arguments([], None, [], [], [], None, [])
        return node

    def visit_AsyncFunctionDef(self, node):  # noqa: N802
        return self.visit_FunctionDef(node)

    def visit_Call(self, node):  # noqa: N802
        node = self.generic_visit(node)
        node.args = []
        node.keywords = []
        return node


def semantic_fingerprint(text: str) -> str | None:
    try:
        tree = ast.parse(text)
    except SyntaxError:
        return None
    tree = RemoveMechanicalShape().visit(tree)
    return hashlib.sha256(ast.dump(tree, include_attributes=False).encode()).hexdigest()


def entities_in_range(path: Path, start: int, end: int) -> list[str]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (SyntaxError, OSError):
        return []
    rows = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            lo, hi = node.lineno, getattr(node, "end_lineno", node.lineno)
            if hi >= start and lo <= end:
                rows.append(node.name)
    return rows


def public_result(script: Path, workspace: Path) -> dict:
    run = subprocess.run(
        ["python", str(script), str(workspace)], capture_output=True, text=True, timeout=30
    )
    if run.returncode != 0:
        return {"status": "ERROR", "returncode": run.returncode, "stderr_sha256": hashlib.sha256(run.stderr.encode()).hexdigest()}
    try:
        return json.loads(run.stdout)
    except json.JSONDecodeError:
        return {"status": "ERROR", "stdout_sha256": hashlib.sha256(run.stdout.encode()).hexdigest()}


def stable_closure(states: list[bool]) -> int | None:
    for index, value in enumerate(states):
        if value and all(states[index:]):
            return index + 1
    return None


def median(values):
    values = [x for x in values if x is not None]
    return statistics.median(values) if values else None


def summarize(rows: list[dict]) -> dict:
    fields = [
        "first_edit_request",
        "mechanical_closure_request",
        "requests_used_before_mechanical_closure",
        "requests_remaining_after_mechanical_closure",
        "mechanical_edit_requests",
        "semantic_edit_requests",
        "verification_requests",
        "accepted_edits",
        "tokens_before_mechanical_closure",
        "tokens_after_mechanical_closure",
        "manual_mechanical_files_count",
    ]
    return {
        "n": len(rows),
        "medians": {field: median([row[field] for row in rows]) for field in fields},
        "exact_distributions": {field: [row[field] for row in rows] for field in fields},
    }


def main() -> None:
    attribution = load(NEXT05 / "BASELINE-FAILURE-ATTRIBUTION.json")
    shadow = {row["id"]: row for row in load(NEXT05 / "SHADOW-SIGNATURE-ANALYSIS.json")["rows"]}
    rows = attribution["rows"]
    assert len(rows) == 12
    decomposition = []
    closure_rows = []

    for frozen in rows:
        run_id = frozen["id"]
        phase_dir = "stage-a" if frozen["phase"] == "stage-a" else "stage-b"
        task = PRIVATE / "study" / phase_dir / run_id
        evidence = PRIVATE / (phase_dir + "-evidence") / run_id
        summary = load(evidence / "summary.json")
        generation_requests = summary["metrics"]["generation_requests"]
        with tempfile.TemporaryDirectory(prefix="alva-synth-02-") as temp:
            workspace = Path(temp) / "workspace"
            shutil.copytree(task / "baseline", workspace)
            current_revision = summary["initial_revision"]
            request_rows = []
            cumulative_tokens = 0
            mechanical_states: list[bool] = []
            semantic_states: list[bool] = []
            accepted_edits = 0
            mechanical_requests: set[int] = set()
            semantic_requests: set[int] = set()
            verification_requests: set[int] = set()
            manual_mechanical_files: set[str] = set()
            observed_mechanical_relations: set[str] = set()

            for ordinal in range(1, generation_requests + 1):
                usage_path = evidence / f"response-accounting-{ordinal:02}.json"
                usage = load(usage_path)["usage"] if usage_path.exists() else None
                if usage:
                    cumulative_tokens += usage["total"]
                tool_paths = sorted(evidence.glob(f"tool-{ordinal:02}-*.json"))
                tools = []
                inspected_files: set[str] = set()
                inspected_entities: set[str] = set()
                relations_changed: list[str] = []
                semantic_value_changed = False
                request_mechanical = False
                request_semantic = False
                request_recovery = False
                request_verification = False

                for tool_path in tool_paths:
                    record = load(tool_path)
                    call, response = record["call"], record["response"]
                    name = call["name"]
                    args = json.loads(call.get("arguments") or "{}")
                    tools.append({"name": name, "arguments": args, "response": response})
                    if name == "read" and isinstance(args.get("path"), str):
                        inspected_files.add(args["path"])
                        inspected_entities.update(
                            entities_in_range(
                                workspace / args["path"],
                                int(args.get("start_line", 1)),
                                int(args.get("end_line", 10**9)),
                            )
                        )
                    elif name == "search":
                        payload = response.get("matches") if isinstance(response, dict) else None
                        if isinstance(payload, list):
                            for match in payload:
                                if isinstance(match, dict) and isinstance(match.get("path"), str):
                                    inspected_files.add(match["path"])
                                    line = int(match.get("line", 1))
                                    inspected_entities.update(entities_in_range(workspace / match["path"], line, line))
                    if name in ("check", "test"):
                        request_verification = True
                        verification_requests.add(ordinal)
                    code = None
                    if isinstance(response, dict) and isinstance(response.get("error"), dict):
                        code = response["error"].get("code")
                    if code == "STALE_REVISION" or (name == "edit_exact" and not response.get("accepted_mutation", False)):
                        request_recovery = True
                    if name != "edit_exact" or not response.get("accepted_mutation", False):
                        continue

                    path = workspace / args["path"]
                    before_text = path.read_text(encoding="utf-8")
                    if before_text.count(args["old"]) != 1:
                        raise RuntimeError(f"{run_id} request {ordinal}: exact replay mismatch")
                    before_mech = mechanical(workspace, task / "reference")
                    before_sem = semantic_fingerprint(before_text)
                    after_text = before_text.replace(args["old"], args["new"], 1)
                    path.write_text(after_text, encoding="utf-8", newline="")
                    after_mech = mechanical(workspace, task / "reference")
                    after_sem = semantic_fingerprint(after_text)
                    current_revision = response.get("revision", current_revision)
                    accepted_edits += 1
                    before_missing, after_missing = set(before_mech["missing"]), set(after_mech["missing"])
                    delta = sorted((before_missing - after_missing) | (after_missing - before_missing))
                    if delta:
                        request_mechanical = True
                        mechanical_requests.add(ordinal)
                        manual_mechanical_files.add(args["path"])
                        relations_changed.extend(delta)
                        observed_mechanical_relations.update(delta)
                    if before_sem != after_sem:
                        request_semantic = True
                        semantic_requests.add(ordinal)
                        semantic_value_changed = True

                mech = mechanical(workspace, task / "reference")
                pub = public_result(task / "PUBLIC.py", workspace)
                mechanical_states.append(mech["complete"])
                semantic_states.append(pub.get("status") == "PASS")
                if request_recovery:
                    phase = "RECOVERY"
                elif request_mechanical and request_semantic:
                    phase = "MIXED_OR_UNCLASSIFIABLE"
                elif request_mechanical:
                    phase = "MECHANICAL_PROPAGATION"
                elif request_semantic:
                    phase = "SEMANTIC_VALUE_RESOLUTION"
                elif request_verification:
                    phase = "VERIFICATION"
                else:
                    phase = "DISCOVERY"
                request_rows.append(
                    {
                        "request_ordinal": ordinal,
                        "phase": phase,
                        "files_inspected": sorted(inspected_files),
                        "entities_inspected": sorted(inspected_entities),
                        "tool_calls": tools,
                        "accepted_text_mutations": sum(
                            1 for item in tools if item["name"] == "edit_exact" and item["response"].get("accepted_mutation")
                        ),
                        "rejected_mutations": sum(
                            1 for item in tools if item["name"] == "edit_exact" and not item["response"].get("accepted_mutation")
                        ),
                        "mechanical_signature_relations_changed": sorted(set(relations_changed)),
                        "semantic_value_decisions_changed": semantic_value_changed,
                        "compiler_check_state": next((
                            item["response"].get("result")
                            if item["name"] == "check"
                            else item["response"].get("automatic_check")
                            for item in reversed(tools)
                            if item["name"] == "check" or item["response"].get("automatic_check") is not None
                        ), None),
                        "public_verifier_state": pub,
                        "current_revision": current_revision,
                        "remaining_known_mechanical_obligations": mech["missing"],
                        "provider_usage": usage,
                        "cumulative_provider_tokens": cumulative_tokens,
                    }
                )

            mechanical_closure = stable_closure(mechanical_states)
            semantic_closure = stable_closure(semantic_states)
            before_tokens = request_rows[mechanical_closure - 1]["cumulative_provider_tokens"] if mechanical_closure else None
            total_tokens = request_rows[-1]["cumulative_provider_tokens"] if request_rows else 0
            metric = {
                "id": run_id,
                "phase": frozen["phase"],
                "archetype": frozen["archetype"],
                "final_correct": frozen["final_correct"],
                "failure_class": frozen["failure_class"],
                "stop": frozen["stop"],
                "generation_requests": generation_requests,
                "first_edit_request": frozen["metrics"]["first_edit_request"],
                "mechanical_closure_request": mechanical_closure,
                "semantic_value_closure_request": semantic_closure,
                "requests_used_before_mechanical_closure": mechanical_closure,
                "requests_remaining_after_mechanical_closure": generation_requests - mechanical_closure if mechanical_closure else None,
                "accepted_edits": accepted_edits,
                "mechanical_edit_requests": len(mechanical_requests),
                "semantic_edit_requests": len(semantic_requests),
                "verification_requests": len(verification_requests),
                "tokens_before_mechanical_closure": before_tokens,
                "tokens_after_mechanical_closure": total_tokens - before_tokens if before_tokens is not None else None,
                "manual_mechanical_files": sorted(manual_mechanical_files),
                "manual_mechanical_files_count": len(manual_mechanical_files),
                "baseline_manual_mechanical_sites": len(observed_mechanical_relations),
                "mechanical_relations_operator_handles": shadow[run_id]["mechanical_sites_operator_would_handle"],
                "typed_holes_operator_creates": shadow[run_id]["typed_holes_operator_would_create"],
            }
            decomposition.append({**metric, "requests": request_rows})
            closure_rows.append(metric)

    semantic_failures = [row for row in closure_rows if row["failure_class"] == "SEMANTIC_HOLE_VALUE_FAILURE"]
    successes = [row for row in closure_rows if row["final_correct"]]
    stale = [row for row in closure_rows if row["failure_class"] == "GENUINE_STALE_WORKFLOW_FAILURE"]
    assert len(successes) == 3 and len(semantic_failures) == 8 and len(stale) == 1

    compression = []
    for row in closure_rows:
        relations = row["mechanical_relations_operator_handles"]
        holes = row["typed_holes_operator_creates"]
        compression.append(
            {
                "id": row["id"],
                "mechanical_relations_operator_handles": relations,
                "typed_holes_operator_creates": holes,
                "baseline_manual_mechanical_sites": row["baseline_manual_mechanical_sites"],
                "baseline_manual_mechanical_files": row["manual_mechanical_files"],
                "baseline_mechanical_edit_requests": row["mechanical_edit_requests"],
                "baseline_requests_before_mechanical_closure": row["requests_used_before_mechanical_closure"],
                "mechanical_relation_compression": relations / max(1, holes),
                "request_compression_upper_bound": max(0, row["mechanical_edit_requests"] - 1),
                "causal_saving_claimed": False,
            }
        )

    pathway = []
    for row in semantic_failures:
        conditions = {
            "A_substantial_deterministic_mechanical_work": row["mechanical_relations_operator_handles"] >= 20,
            "B_multiple_model_mediated_mechanical_interactions": row["mechanical_edit_requests"] >= 3,
            "C_stable_mechanical_closure": row["mechanical_closure_request"] is not None,
            "D_semantic_work_unresolved": row["semantic_value_closure_request"] is None,
            "E_little_budget_after_mechanical_closure": row["requests_remaining_after_mechanical_closure"] is not None and row["requests_remaining_after_mechanical_closure"] <= 4,
            "F_budget_exhausted_without_semantic_completion": row["stop"] == "MAX_REQUESTS" and row["semantic_value_closure_request"] is None,
        }
        pathway.append({"id": row["id"], "conditions": conditions, "all_A_to_F": all(conditions.values())})

    closed_failures = [row for row in semantic_failures if row["mechanical_closure_request"] is not None]
    gate = {
        "G1_at_least_6_of_8_failures_have_stable_mechanical_closure": len(closed_failures) >= 6,
        "G2_median_requests_remaining_after_closure_le_4": median([row["requests_remaining_after_mechanical_closure"] for row in closed_failures]) <= 4 if closed_failures else False,
        "G3_median_baseline_mechanical_edit_requests_ge_3": median([row["mechanical_edit_requests"] for row in semantic_failures]) >= 3,
        "G4_median_operator_relations_handled_ge_20": median([row["mechanical_relations_operator_handles"] for row in semantic_failures]) >= 20,
        "G5_median_typed_holes_created_le_5": median([row["typed_holes_operator_creates"] for row in semantic_failures]) <= 5,
        "G6_at_least_6_failures_terminate_MAX_REQUESTS": sum(row["stop"] == "MAX_REQUESTS" for row in semantic_failures) >= 6,
        "G7_no_common_path_or_harness_defect": all(not load((PRIVATE / (row["phase"] + "-evidence") / row["id"] / "summary.json"))["invalid"] for row in semantic_failures),
    }
    disposition = (
        "MECHANICAL_OFFLOAD_BUDGET_TRANSFER_DESIGN_CANDIDATE"
        if all(gate.values())
        else "MECHANICAL_OFFLOAD_BUDGET_TRANSFER_NOT_SUPPORTED_AS_DESIGN_CANDIDATE"
    )

    save("TRAJECTORY-DECOMPOSITION.json", {"schema": "alva.synth-02.trajectory-decomposition.v1", "rows": decomposition})
    save("MECHANICAL-CLOSURE-METRICS.json", {"schema": "alva.synth-02.mechanical-closure.v1", "rows": closure_rows})
    save("SEMANTIC-CLOSURE-METRICS.json", {"schema": "alva.synth-02.semantic-closure.v1", "rows": [{"id": r["id"], "semantic_value_closure_request": r["semantic_value_closure_request"], "final_correct": r["final_correct"]} for r in closure_rows]})
    comparison = {"schema": "alva.synth-02.success-failure-comparison.v1", "final_correct": summarize(successes), "semantic_hole_value_failure": summarize(semantic_failures)}
    save("SUCCESS-FAILURE-COMPARISON.json", comparison)
    save("OPERATOR-COMPRESSION-ANALYSIS.json", {"schema": "alva.synth-02.operator-compression.v1", "rows": compression, "medians": {"mechanical_relations_handled": median([r["mechanical_relations_operator_handles"] for r in compression]), "typed_holes": median([r["typed_holes_operator_creates"] for r in compression]), "request_compression_upper_bound": median([r["request_compression_upper_bound"] for r in compression])}, "boundary": "REQUEST_COMPRESSION_UPPER_BOUND is descriptive, not an estimated causal saving."})
    save("BUDGET-TRANSFER-PATHWAY-MATRIX.json", {"schema": "alva.synth-02.pathway-matrix.v1", "rows": pathway, "condition_true_counts": {letter: sum(row["conditions"][key] for row in pathway) for letter, key in zip("ABCDEF", next(iter(pathway))["conditions"])}, "all_A_to_F_count": sum(row["all_A_to_F"] for row in pathway)})

    source_hashes = {
        "NEXT-05/BASELINE-FAILURE-ATTRIBUTION.json": sha256(NEXT05 / "BASELINE-FAILURE-ATTRIBUTION.json"),
        "NEXT-05/SHADOW-SIGNATURE-ANALYSIS.json": sha256(NEXT05 / "SHADOW-SIGNATURE-ANALYSIS.json"),
        "NEXT-05/VALIDATION.json": sha256(NEXT05 / "VALIDATION.json"),
        "PRIVATE/ALVA-NEXT-05-RAW-EVIDENCE.zip": sha256(PRIVATE / "ALVA-NEXT-05-RAW-EVIDENCE.zip"),
    }
    save("VALIDATION.json", {"schema": "alva.synth-02.validation.v1", "status": "PASS", "research_start": "be094f9debfe7a59c29143cd4dffdea62fc6e189", "l4_runs_decomposed": len(closure_rows), "successful_runs": len(successes), "semantic_hole_failures": len(semantic_failures), "stale_failures": len(stale), "gate": gate, "disposition": disposition, "provider_generation_calls": 0, "input_token_api_calls": 0, "treatment_calls": 0, "core_modified": False, "historical_frozen_artifacts_modified": False, "secret_committed": False, "source_hashes": source_hashes})
    print(json.dumps({"disposition": disposition, "gate": gate, "comparison": comparison, "pathway": pathway}, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
