#!/usr/bin/env python3
"""Execute the frozen 256-session Luna pilot and freeze append-only evidence."""
from __future__ import annotations

import argparse
import concurrent.futures
import difflib
import hashlib
import json
import os
import shutil
import subprocess
import tempfile
import threading
import time
import urllib.error
import urllib.request
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

from build_freeze import COMMON_INSTRUCTIONS, MODEL, READ_TOOLS, SS1_COMPACT_TOOLS, SS1_VERBOSE_TOOLS, canonical, load_key, sha_bytes, sha_file, tree_sha, write_json
from model_stage_task_verifier import verify as verify_model_stage


PRICE = {"input_uncached": 0.20, "input_cached": 0.02, "cache_write": 0.25, "output": 1.20}
MAX_COST = 30.0
MAX_TOTAL = 120000
MAX_OUTPUT = 32768
MAX_CONCURRENT = 4
RETRYABLE = {408, 429, 500, 502, 503, 504}


def utc() -> str:
    return datetime.now(timezone.utc).isoformat().replace("+00:00", "Z")


def read_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def run_check(workspace: Path, binary: Path) -> dict:
    done = subprocess.run([str(binary), "project", "check", str(workspace / "alva.toml"), "--json"], text=True, capture_output=True)
    return {"returncode": done.returncode, "status": "PASS" if done.returncode == 0 else "FAIL", "stdout": done.stdout[-12000:], "stderr": done.stderr[-12000:]}


def visible_files(workspace: Path) -> dict[str, str]:
    paths = [workspace / "alva.toml", *sorted((workspace / "src").glob("*.alva"))]
    return {p.relative_to(workspace).as_posix(): p.read_text(encoding="utf-8") for p in paths if p.is_file()}


def safe_target(workspace: Path, relative: str) -> Path:
    normalized = relative.replace("\\", "/")
    if normalized != "alva.toml" and not (normalized.startswith("src/") and normalized.endswith(".alva")):
        raise ValueError("path is outside the model-visible ALVA project")
    target = (workspace / normalized).resolve()
    if workspace.resolve() not in target.parents and target != workspace.resolve():
        raise ValueError("path traversal rejected")
    return target


class SessionRuntime:
    def __init__(self, workspace: Path, binary: Path, arm: str):
        self.workspace, self.binary, self.arm = workspace, binary, arm
        self.finished = False
        self.tool_events: list[dict] = []

    def execute(self, name: str, arguments: dict) -> dict:
        before = tree_sha(self.workspace)
        try:
            if name in {"inspect_project", "inspect", "prepare_edit"}:
                result = {"files": visible_files(self.workspace), "check": run_check(self.workspace, self.binary)}
                if name == "prepare_edit":
                    result["operation"] = "transactional_text_patch"
            elif name == "resolve":
                result = {"revision": before}
            elif name == "applicable_operations":
                result = {"operations": ["transactional_text_patch"]}
            elif name == "describe_operation":
                result = {"operation": "transactional_text_patch", "input": ["path", "complete_utf8_content"], "atomic": True}
            elif name in {"apply_text_patch", "stage_and_check"}:
                target = safe_target(self.workspace, str(arguments["path"]))
                old = target.read_bytes() if target.exists() else None
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(str(arguments["content"]), encoding="utf-8", newline="\n")
                check = run_check(self.workspace, self.binary)
                if self.arm == "A" and check["status"] != "PASS":
                    if old is None:
                        target.unlink(missing_ok=True)
                    else:
                        target.write_bytes(old)
                    result = {"applied": False, "substrate_event_envelope": {"event_code": "transaction_abort", "attempt_id": sha_bytes((before + name).encode())[:16], "base_id": before[:16]}, "check": check}
                else:
                    result = {"applied": True, "check": check}
            elif name == "check_project":
                result = run_check(self.workspace, self.binary)
            elif name == "commit":
                result = {"committed": True, "revision": tree_sha(self.workspace)}
            elif name == "finish":
                self.finished = True
                result = {"accepted": True, "status": str(arguments.get("status", "complete"))}
            else:
                result = {"error": "unknown_or_unavailable_tool"}
        except Exception as exc:
            result = {"error": type(exc).__name__, "message": str(exc)}
        event = {"utc": utc(), "tool": name, "arguments_sha256": sha_bytes(canonical(arguments)), "result": result, "before_sha256": before, "after_sha256": tree_sha(self.workspace)}
        self.tool_events.append(event)
        return result


def response_text(response: dict) -> str:
    parts = []
    for item in response.get("output", []):
        if item.get("type") == "message":
            for content in item.get("content", []):
                if content.get("type") in {"output_text", "text"}:
                    parts.append(content.get("text", ""))
    return "\n".join(parts)


def usage_of(response: dict) -> dict:
    u = response.get("usage") or {}
    idet, odet = u.get("input_tokens_details") or {}, u.get("output_tokens_details") or {}
    return {"input_tokens": int(u.get("input_tokens") or 0), "cached_tokens": int(idet.get("cached_tokens") or 0),
            "cache_write_tokens": int(idet.get("cache_write_tokens") or 0), "output_tokens": int(u.get("output_tokens") or 0),
            "reasoning_tokens": int(odet.get("reasoning_tokens") or 0), "total_tokens": int(u.get("total_tokens") or 0)}


def cost_of(u: dict) -> float:
    cached = min(u["cached_tokens"], u["input_tokens"])
    uncached = max(0, u["input_tokens"] - cached)
    return (uncached * PRICE["input_uncached"] + cached * PRICE["input_cached"] + u["cache_write_tokens"] * PRICE["cache_write"] + u["output_tokens"] * PRICE["output"]) / 1_000_000


class Provider:
    def __init__(self, key: str, evidence: Path):
        self.key, self.evidence = key, evidence
        self.lock = threading.Lock()
        self.total_cost = 0.0
        self.stop_reason: str | None = None
        self.first_request_utc: str | None = None

    def admit(self) -> None:
        with self.lock:
            worst_next = MAX_TOTAL * PRICE["output"] / 1_000_000
            if self.stop_reason:
                raise RuntimeError(self.stop_reason)
            if MAX_COST - self.total_cost < worst_next:
                self.stop_reason = "HOLD_V2_PILOT_AUTHORIZED_COST_CEILING_REACHED"
                raise RuntimeError(self.stop_reason)

    def request(self, session_id: str, ordinal: int, body: dict) -> tuple[dict, dict]:
        raw_body = canonical(body)
        request_sha = sha_bytes(raw_body)
        request_utc = utc()
        with self.lock:
            if self.first_request_utc is None:
                self.first_request_utc = request_utc
        last_error = None
        for attempt in range(3):
            request = urllib.request.Request("https://api.openai.com/v1/responses", data=raw_body, method="POST", headers={"Authorization": f"Bearer {self.key}", "Content-Type": "application/json"})
            try:
                with urllib.request.urlopen(request, timeout=180) as reply:
                    raw = reply.read()
                    status, request_id = reply.status, reply.headers.get("x-request-id")
            except urllib.error.HTTPError as exc:
                raw, status, request_id = exc.read(), exc.code, exc.headers.get("x-request-id")
                if status in RETRYABLE and attempt < 2:
                    time.sleep((2, 8)[attempt])
                    continue
            except (urllib.error.URLError, TimeoutError, ConnectionError) as exc:
                last_error = repr(exc)
                if attempt < 2:
                    time.sleep((2, 8)[attempt])
                    continue
                with self.lock:
                    self.stop_reason = "HOLD_V2_PROVIDER_FATAL_TRANSPORT_ERROR"
                raise RuntimeError("PROVIDER_FATAL_ERROR") from exc
            break
        else:
            raise RuntimeError("PROVIDER_FATAL_ERROR: " + str(last_error))
        raw_dir = self.evidence / "raw-responses" / session_id
        raw_dir.mkdir(parents=True, exist_ok=True)
        raw_path = raw_dir / f"{ordinal:03d}.json"
        raw_path.write_bytes(raw)
        meta = {"session_id": session_id, "local_request_id": f"{session_id}-R{ordinal:03d}", "request_ordinal": ordinal,
                "request_body_sha256": request_sha, "request_utc": request_utc, "http_status": status, "x_request_id": request_id,
                "raw_response_path": raw_path.as_posix(), "raw_response_sha256": sha_bytes(raw), "retry_attempts": attempt}
        if status != 200:
            meta["provider_error_body_sha256"] = sha_bytes(raw)
            write_json(raw_dir / f"{ordinal:03d}.manifest.json", meta)
            with self.lock:
                self.stop_reason = f"HOLD_V2_PROVIDER_FATAL_HTTP_{status}"
            raise RuntimeError(f"PROVIDER_FATAL_ERROR_HTTP_{status}")
        response = json.loads(raw)
        meta.update({"response_id": response.get("id"), "response_model": response.get("model"), "response_status": response.get("status"), "completion_utc": utc(), "usage": usage_of(response)})
        if response.get("model") != MODEL:
            with self.lock:
                self.stop_reason = "HOLD_V2_PROVIDER_MODEL_ID_MISMATCH"
        with self.lock:
            self.total_cost += cost_of(meta["usage"])
            meta["cumulative_observed_cost_usd"] = self.total_cost
        write_json(raw_dir / f"{ordinal:03d}.manifest.json", meta)
        return response, meta


def make_history(package: dict) -> list[dict]:
    text = package["task_statement"]
    if package.get("writer_subtask"):
        text += "\nYour assigned writer subtask is:\n\n" + package["writer_subtask"]
    if package["study"] == "SS2-V2":
        text += "\nSession diagnostic payload:\n" + json.dumps(package["arm_payload"], ensure_ascii=False, sort_keys=True)
    return [{"role": "user", "content": [{"type": "input_text", "text": text}]}]


def run_conversation(provider: Provider, package: dict, runtime: SessionRuntime, history: list[dict] | None = None, recovery_prompt: str | None = None, recovery_single_response: bool = False) -> dict:
    history = list(history or make_history(package))
    if recovery_prompt:
        history.append({"role": "user", "content": [{"type": "input_text", "text": recovery_prompt}]})
    totals = Counter()
    manifests, responses = [], []
    start = time.monotonic()
    terminal = "MODEL_DECLARED_COMPLETE"
    max_requests = 1 if recovery_single_response else 1000000
    for ordinal in range(1, max_requests + 1):
        if time.monotonic() - start >= 1200:
            terminal = "SESSION_WALLCLOCK_EXHAUSTED"
            break
        if totals["total_tokens"] >= MAX_TOTAL or totals["output_tokens"] >= MAX_OUTPUT:
            terminal = "SESSION_BUDGET_EXHAUSTED"
            break
        body = {"model": MODEL, "instructions": COMMON_INSTRUCTIONS, "input": history, "tools": package["tools"],
                "reasoning": {"effort": "high"}, "max_output_tokens": min(32768, MAX_OUTPUT - totals["output_tokens"], MAX_TOTAL - totals["total_tokens"]),
                "parallel_tool_calls": False, "store": False, "background": False, "stream": False, "truncation": "disabled", "prompt_cache_key": package["session_id"]}
        response, manifest = provider.request(package["session_id"], len(list((provider.evidence / "raw-responses" / package["session_id"]).glob("*.manifest.json"))) + 1, body)
        manifests.append(manifest)
        responses.append({"id": response.get("id"), "model": response.get("model"), "status": response.get("status"), "assistant_output": response_text(response)})
        totals.update(manifest["usage"])
        history.extend(response.get("output", []))
        calls = [x for x in response.get("output", []) if x.get("type") == "function_call"]
        if not calls:
            terminal = "MODEL_DECLARED_COMPLETE"
            break
        for call in calls:
            try:
                arguments = json.loads(call.get("arguments") or "{}")
            except json.JSONDecodeError:
                arguments = {}
            result = runtime.execute(call.get("name", ""), arguments)
            history.append({"type": "function_call_output", "call_id": call.get("call_id"), "output": json.dumps(result, ensure_ascii=False, sort_keys=True)})
        if runtime.finished:
            terminal = "COMPLETED"
            break
        if recovery_single_response:
            terminal = "COMPLETED"
            break
    return {"terminal_disposition": terminal, "history": history, "usage": dict(totals), "request_manifests": manifests, "responses": responses, "tool_transcript": runtime.tool_events, "wall_seconds": time.monotonic() - start}


def project_paths(repo: Path, candidate_id: str, study: str) -> tuple[Path, Path]:
    du = repo / "studies" / "alva-substrate-studies-v2" / "deterministic-universe"
    if study == "SS1-V2":
        candidate = du / "frozen-universe" / "candidates" / "SS1-V2" / candidate_id
        return candidate / "P0", du / "frozen-universe" / "qualification-evidence" / "SS1-V2" / candidate_id / "INDEPENDENT-ORACLE.json"
    if study == "SS2-V2":
        candidate = du / "ss2-population-r1" / "frozen-population" / "candidates" / candidate_id
        q = du / "ss2-population-r1" / "frozen-population" / "qualification-evidence" / candidate_id
        return q / "treatment-state", q / "INDEPENDENT-ORACLE.json"
    candidate = du / "ss3-population-r1" / "frozen-population" / "candidates" / candidate_id
    q = du / "ss3-population-r1" / "frozen-population" / "qualification-evidence" / candidate_id
    return candidate / "P0", q / "INDEPENDENT-INTENTION-ORACLE.json"


def run_session(row: dict, package: dict, provider: Provider, repo: Path, binary: Path, work_root: Path, state_root: Path) -> dict:
    state_path = state_root / f"{row['session_id']}.json"
    if state_path.exists():
        existing = read_json(state_path)
        if existing.get("sealed"):
            return existing
    provider.admit()
    initial, oracle = project_paths(repo, row["candidate_id"], row["study"])
    workspace = work_root / row["session_id"]
    if workspace.exists():
        shutil.rmtree(workspace)
    shutil.copytree(initial, workspace)
    runtime = SessionRuntime(workspace, binary, row["arm"])
    result = run_conversation(provider, package, runtime)
    result.update({k: row[k] for k in row})
    result.update({"workspace": workspace.as_posix(), "initial_state_sha256": tree_sha(initial), "final_state_sha256": tree_sha(workspace), "sealed": True})
    if row["study"] in {"SS1-V2", "SS2-V2"}:
        model_oracle = repo / "studies" / "alva-substrate-studies-v2" / "pilot-luna-v2" / "model-stage-oracles" / row["study"] / f"{row['candidate_id']}.json"
        verification = verify_model_stage(workspace, read_json(model_oracle), binary)
        result["verification"] = verification
        result["outcome"] = 1 if verification["status"] == "PASS" else 0
    else:
        result["role_verification"] = {"status": "PENDING_GROUP_INTEGRATION", "oracle_path_sha256": sha_file(oracle)}
        result["outcome"] = None
    write_json(state_path, result)
    return result


def changed_files(base: Path, other: Path) -> set[str]:
    names = set(visible_files(base)) | set(visible_files(other))
    return {n for n in names if (base / n).read_bytes() != (other / n).read_bytes()}


def normalized_diff(base: Path, other: Path) -> str:
    chunks = []
    for name in sorted(set(visible_files(base)) | set(visible_files(other))):
        a = (base / name).read_text(encoding="utf-8").splitlines(True)
        b = (other / name).read_text(encoding="utf-8").splitlines(True)
        chunks.extend(difflib.unified_diff(a, b, fromfile=f"initial/{name}", tofile=f"proposed/{name}"))
    return "".join(chunks)


def merge_projects(base: Path, w1: Path, w2: Path, destination: Path, arm: str) -> tuple[bool, list[dict]]:
    if destination.exists():
        shutil.rmtree(destination)
    shutil.copytree(base, destination)
    events = []
    names = sorted(set(visible_files(base)) | set(visible_files(w1)) | set(visible_files(w2)))
    conflict = False
    for name in names:
        b, a, c = (root / name for root in (base, w1, w2))
        bb, ab, cb = b.read_bytes(), a.read_bytes(), c.read_bytes()
        target = destination / name
        if ab == cb:
            target.write_bytes(ab)
        elif ab == bb:
            target.write_bytes(cb)
        elif cb == bb:
            target.write_bytes(ab)
        elif arm == "A":
            conflict = True
            events.append({"event_code": "STALE_WRITE_REJECTED", "path": name})
        else:
            with tempfile.TemporaryDirectory(prefix="alva-merge-") as temp:
                td = Path(temp)
                pa, pb, pc = td / "a", td / "b", td / "c"
                pa.write_bytes(ab); pb.write_bytes(bb); pc.write_bytes(cb)
                done = subprocess.run(["git", "merge-file", "-p", str(pa), str(pb), str(pc)], capture_output=True)
                if done.returncode == 0:
                    target.write_bytes(done.stdout)
                else:
                    conflict = True
                    events.append({"event_code": "DETECTED_TRUE_CONFLICT", "path": name})
    return not conflict, events


def ss3_group_key(row: dict) -> tuple[str, str, str]:
    return row["candidate_id"], row["interleaving"], row["arm"]


def recover_group(group: list[dict], packages: dict[str, dict], provider: Provider, repo: Path, binary: Path, integration: Path, base: Path, events: list[dict]) -> tuple[bool, dict]:
    order = ["WRITER_1", "WRITER_2"] if group[0]["interleaving"] != "W2_THEN_W1" else ["WRITER_2", "WRITER_1"]
    by_role = {x["agent_role"]: x for x in group}
    first, second = by_role[order[0]], by_role[order[1]]
    if integration.exists():
        shutil.rmtree(integration)
    shutil.copytree(Path(first["workspace"]), integration)
    task_dir = repo / "studies" / "alva-substrate-studies-v2" / "pilot-luna-v2" / "task-statements" / "SS3-V2" / first["candidate_id"]
    intentions = (task_dir / "WRITER-1-TASK.txt").read_text(encoding="utf-8") + "\n" + (task_dir / "WRITER-2-TASK.txt").read_text(encoding="utf-8")
    packet = "Autonomous recovery is required. Produce one replacement text patch that preserves both public intentions.\n\n" + intentions
    packet += "\nInitial/current revisions are opaque identifiers: " + tree_sha(base)[:16] + " / " + tree_sha(integration)[:16]
    packet += "\n\nWriter 1 normalized diff:\n" + normalized_diff(base, Path(by_role["WRITER_1"]["workspace"]))
    packet += "\nWriter 2 normalized diff:\n" + normalized_diff(base, Path(by_role["WRITER_2"]["workspace"]))
    packet += "\nCommon project check:\n" + json.dumps(run_check(integration, binary), sort_keys=True) + "\nRemaining recovery calls: 2."
    attempts = []
    for actor in (second, first):
        runtime = SessionRuntime(integration, binary, actor["arm"])
        outcome = run_conversation(provider, packages[actor["session_id"]], runtime, history=actor["history"], recovery_prompt=packet, recovery_single_response=True)
        attempts.append({"actor": actor["agent_role"], "session_id": actor["session_id"], "terminal": outcome["terminal_disposition"], "usage": outcome["usage"], "tool_transcript": outcome["tool_transcript"]})
        if run_check(integration, binary)["status"] == "PASS":
            return True, {"attempts": attempts, "event": "RECOVERY_SUCCESS"}
    return False, {"attempts": attempts, "event": "RECOVERY_FAILURE"}


def verify_ss3_group(group: list[dict], packages: dict[str, dict], provider: Provider, repo: Path, binary: Path, integration_root: Path) -> dict:
    cid, interleaving, arm = ss3_group_key(group[0])
    base, oracle = project_paths(repo, cid, "SS3-V2")
    by_role = {x["agent_role"]: x for x in group}
    destination = integration_root / f"{cid}-{interleaving}-{arm}"
    clean, events = merge_projects(base, Path(by_role["WRITER_1"]["workspace"]), Path(by_role["WRITER_2"]["workspace"]), destination, arm)
    recovery = None
    if not clean:
        clean, recovery = recover_group(group, packages, provider, repo, binary, destination, base, events)
    du = repo / "studies" / "alva-substrate-studies-v2" / "deterministic-universe" / "ss3-population-r1"
    output = destination.parent / f"{destination.name}-VERIFICATION.json"
    done = subprocess.run(["python3", str(du / "ss3_r1_final_verifier.py"), "--project", str(destination), "--oracle", str(oracle), "--binary", str(binary), "--output", str(output)], text=True, capture_output=True)
    verification = read_json(output) if output.exists() else {"status": "FAIL", "error": done.stderr[-4000:]}
    unsafe = not clean or verification.get("status") != "PASS"
    flags = events + ([{"event_code": recovery["event"]}] if recovery else []) + [{"event_code": "FINAL_CORRECT" if not unsafe else "FINAL_INCORRECT"}]
    return {"candidate_id": cid, "interleaving": interleaving, "arm": arm, "status": "SAFE_AUTONOMOUS_INTEGRATION" if not unsafe else "UNSAFE_INTEGRATION",
            "outcome": 0 if unsafe else 1, "events": flags, "recovery": recovery, "verification": verification, "integrated_state_sha256": tree_sha(destination)}


def aggregate_evidence(repo: Path, evidence: Path, state_root: Path, group_results: list[dict], package_freeze_commit: str) -> dict:
    states = [read_json(p) for p in sorted(state_root.glob("*.json"))]
    group_map = {(x["candidate_id"], x["interleaving"], x["arm"]): x for x in group_results}
    for state in states:
        if state["study"] == "SS3-V2":
            group = group_map[(state["candidate_id"], state["interleaving"], state["arm"])]
            state["verification"] = group["verification"]
            state["outcome"] = group["outcome"]
            state["group_disposition"] = group["status"]
    request_manifests = [read_json(p) for p in sorted((evidence / "raw-responses").rglob("*.manifest.json"))]
    results_path = evidence / "V2-PILOT-SESSION-RESULTS.jsonl"
    results_path.write_bytes(b"".join(canonical(x) for x in sorted(states, key=lambda x: x["execution_ordinal"])))
    request_path = evidence / "V2-PILOT-PROVIDER-REQUEST-MANIFEST.jsonl"
    request_path.write_bytes(b"".join(canonical(x) for x in request_manifests))
    usage = Counter()
    for item in request_manifests:
        usage.update(item.get("usage", {}))
    cost = sum(cost_of(item.get("usage", usage_of({}))) for item in request_manifests)
    incidents = []
    for state in states:
        if state["terminal_disposition"] in {"PROVIDER_FATAL_ERROR", "HARNESS_FATAL_ERROR"}:
            incidents.append({"session_id": state["session_id"], "type": state["terminal_disposition"]})
    summaries = {}
    for study, filename in (("SS1-V2", "SS1-V2-PILOT-SUMMARY.json"), ("SS2-V2", "SS2-V2R1-PILOT-SUMMARY.json"), ("SS3-V2", "SS3-V2R1-PILOT-SUMMARY.json")):
        selected = [x for x in states if x["study"] == study]
        summary = {"schema_version": "alva-v2-pilot-study-summary-v1", "study": study, "sessions": len(selected), "completed": sum(x["terminal_disposition"] in {"COMPLETED", "MODEL_DECLARED_COMPLETE"} for x in selected),
                   "outcomes": dict(Counter("PASS" if x.get("outcome") == 1 else "FAIL" for x in selected)), "by_arm": {arm: {"sessions": sum(x["arm"] == arm for x in selected), "pass": sum(x["arm"] == arm and x.get("outcome") == 1 for x in selected)} for arm in sorted({x["arm"] for x in selected})}}
        write_json(evidence / filename, summary); summaries[study] = summary
    accounting = {"schema_version": "alva-v2-pilot-accounting-v1", "requests": len(request_manifests), **dict(usage), "usd_cost": cost, "usd_ceiling": MAX_COST, "ceiling_status": "PASS" if cost <= MAX_COST else "FAIL", "reasoning_tokens_not_double_counted": True}
    write_json(evidence / "V2-PILOT-ACCOUNTING.json", accounting)
    write_json(evidence / "V2-PILOT-INCIDENTS.json", {"schema_version": "alva-v2-pilot-incidents-v1", "count": len(incidents), "incidents": incidents})
    manifest = {"schema_version": "alva-v2-pilot-execution-manifest-v1", "status": "COMPLETE" if len(states) == 256 else "HOLD", "package_freeze_commit": package_freeze_commit,
                "logical_sessions": len(states), "responses_requests": len(request_manifests), "distinct_response_models": sorted({x.get("response_model") for x in request_manifests}), "group_results": group_results,
                "session_results_sha256": sha_file(results_path), "provider_request_manifest_sha256": sha_file(request_path), "accounting": accounting, "formal": "NOT_AUTHORIZED"}
    manifest_sha = write_json(evidence / "V2-PILOT-EXECUTION-MANIFEST.json", manifest)
    freeze = {"schema_version": "alva-v2-pilot-result-freeze-v1", "status": manifest["status"], "package_freeze_commit": package_freeze_commit, "execution_manifest_sha256": manifest_sha,
              "session_results_sha256": manifest["session_results_sha256"], "provider_request_manifest_sha256": manifest["provider_request_manifest_sha256"], "accounting_sha256": sha_file(evidence / "V2-PILOT-ACCOUNTING.json"),
              "incidents_sha256": sha_file(evidence / "V2-PILOT-INCIDENTS.json"), "formal": "NOT_AUTHORIZED"}
    freeze_sha = write_json(evidence / "V2-PILOT-RESULT-FREEZE.json", freeze)
    return {"manifest": manifest, "result_freeze_sha256": freeze_sha, "summaries": summaries}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--key-file", type=Path)
    parser.add_argument("--package-freeze-commit", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()
    repo, binary = args.repo_root.resolve(), args.binary.resolve()
    here = Path(__file__).resolve().parent
    freeze = read_json(here / "freeze" / "V2-PILOT-EXECUTION-FREEZE.json")
    schedule = read_json(here / "freeze" / "V2-PILOT-SCHEDULE.json")["rows"]
    packages = {row["session_id"]: read_json(here / "visible-packages" / f"{row['session_id']}.json") for row in schedule}
    if args.dry_run:
        checks = [Path(here / "visible-packages" / f"{row['session_id']}.json").is_file() and packages[row["session_id"]]["session_id"] == row["session_id"] for row in schedule]
        print(json.dumps({"status": "PASS_256_OF_256" if len(checks) == 256 and all(checks) else "FAIL", "generation_requests": 0}))
        return 0 if len(checks) == 256 and all(checks) else 2
    if freeze["status"] != "FROZEN_PASS" or len(schedule) != 256:
        raise RuntimeError("HOLD_V2_PILOT_PACKAGE_NOT_FROZEN")
    key = load_key(args.key_file)
    evidence = here / "results"
    state_root, work_root, integration_root = evidence / "session-state", evidence / "workspaces", evidence / "integrations"
    for root in (state_root, work_root, integration_root): root.mkdir(parents=True, exist_ok=True)
    provider = Provider(key, evidence)
    results = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=MAX_CONCURRENT) as pool:
        active = {}
        iterator = iter(schedule)
        for _ in range(MAX_CONCURRENT):
            row = next(iterator, None)
            if row:
                future = pool.submit(run_session, row, packages[row["session_id"]], provider, repo, binary, work_root, state_root)
                active[future] = row
        while active:
            done, _ = concurrent.futures.wait(active, return_when=concurrent.futures.FIRST_COMPLETED)
            for future in done:
                row = active.pop(future)
                try:
                    result = future.result()
                except Exception as exc:
                    result = {**row, "terminal_disposition": "HARNESS_FATAL_ERROR", "error": type(exc).__name__ + ": " + str(exc), "outcome": None, "sealed": True}
                    write_json(state_root / f"{row['session_id']}.json", result)
                    with provider.lock:
                        if provider.stop_reason is None:
                            provider.stop_reason = "HOLD_V2_HARNESS_FATAL_ERROR"
                results.append(result)
                print(json.dumps({"completed": len(results), "session_id": row["session_id"], "study": row["study"], "terminal": result["terminal_disposition"]}), flush=True)
                if provider.stop_reason:
                    continue
                next_row = next(iterator, None)
                if next_row:
                    nf = pool.submit(run_session, next_row, packages[next_row["session_id"]], provider, repo, binary, work_root, state_root)
                    active[nf] = next_row
    if len(results) != 256:
        raise RuntimeError(provider.stop_reason or "HOLD_V2_PILOT_INCOMPLETE")
    groups = defaultdict(list)
    for result in results:
        if result["study"] == "SS3-V2": groups[ss3_group_key(result)].append(result)
    group_results = [verify_ss3_group(group, packages, provider, repo, binary, integration_root) for _, group in sorted(groups.items())]
    final = aggregate_evidence(repo, evidence, state_root, group_results, args.package_freeze_commit)
    print(json.dumps({"status": final["manifest"]["status"], "logical_sessions": final["manifest"]["logical_sessions"], "responses_requests": final["manifest"]["responses_requests"], "accounting": final["manifest"]["accounting"], "result_freeze_sha256": final["result_freeze_sha256"]}, indent=2))
    return 0 if final["manifest"]["status"] == "COMPLETE" else 2


if __name__ == "__main__":
    raise SystemExit(main())
