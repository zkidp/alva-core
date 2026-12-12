#!/usr/bin/env python3
"""Run the frozen VNext-03 OLD-vs-NEW developmental comparison."""
from __future__ import annotations

import argparse
import concurrent.futures
import hashlib
import importlib.util
import json
import os
import re
import shutil
import subprocess
import sys
import threading
from collections import Counter, defaultdict
from pathlib import Path

from build_freeze import MODEL, NEW, NEW_BINARY_SHA256, OLD, OLD_BINARY_SHA256, canonical, sha_file, write_json


def load_base(repo: Path):
    pilot = repo / "studies/alva-substrate-studies-v2/pilot-luna-v2"
    sys.path.insert(0, str(pilot))
    saved_freeze = sys.modules.get("build_freeze")
    freeze_spec = importlib.util.spec_from_file_location("build_freeze", pilot / "build_freeze.py")
    pilot_freeze = importlib.util.module_from_spec(freeze_spec)
    assert freeze_spec.loader
    sys.modules["build_freeze"] = pilot_freeze
    freeze_spec.loader.exec_module(pilot_freeze)
    spec = importlib.util.spec_from_file_location("vnext03_base_runner", pilot / "run_pilot.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader
    spec.loader.exec_module(module)
    if saved_freeze is not None:
        sys.modules["build_freeze"] = saved_freeze
    module.MAX_COST = 50.0
    module.MAX_CONCURRENT = 4
    return module


class WriterRuntime:
    def __init__(self, base, workspace: Path, binary: Path, context: dict | None = None):
        self.base = base
        self.inner = base.SessionRuntime(workspace, binary, "A")
        self.context = context
        self.recovery_started = False

    @property
    def finished(self):
        return self.inner.finished

    @property
    def tool_events(self):
        return self.inner.tool_events

    def execute(self, name: str, arguments: dict) -> dict:
        if name == "inspect_recovery_context":
            result = self.context if self.context else {"error": "E_AEP_RECOVERY_NOT_AVAILABLE"}
            self.inner.tool_events.append({"tool": name, "result": result, "before_sha256": self.base.tree_sha(self.inner.workspace), "after_sha256": self.base.tree_sha(self.inner.workspace)})
            return result
        if name == "begin_recovery":
            if not self.context:
                result = {"error": "E_AEP_RECOVERY_NOT_AVAILABLE"}
            else:
                self.recovery_started = True
                result = {"started": True, "validation_state": self.context["validation_state"], "current_revision": self.context["current_revision"]}
            self.inner.tool_events.append({"tool": name, "result": result, "before_sha256": self.base.tree_sha(self.inner.workspace), "after_sha256": self.base.tree_sha(self.inner.workspace)})
            return result
        return self.inner.execute(name, arguments)


class CoreAgent:
    def __init__(self, binary: Path, event_log: Path, session_id: str):
        self.process = subprocess.Popen([str(binary), "agent", "--session-id", session_id, "--event-log", str(event_log)],
            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, encoding="utf-8")
        self.index = 0

    def call(self, tool: str, **arguments) -> dict:
        self.index += 1
        request = {"request_id": f"r{self.index}", "tool": tool, **arguments}
        assert self.process.stdin and self.process.stdout and self.process.stderr
        self.process.stdin.write(json.dumps(request, separators=(",", ":")) + "\n")
        self.process.stdin.flush()
        line = self.process.stdout.readline()
        if not line:
            raise RuntimeError(self.process.stderr.read())
        return json.loads(line)

    def close(self):
        assert self.process.stdin and self.process.stderr
        self.process.stdin.close()
        stderr = self.process.stderr.read()
        code = self.process.wait(timeout=20)
        if code or stderr:
            raise RuntimeError(f"core agent exit={code}: {stderr}")


def public_project(repo: Path, candidate: str) -> Path:
    return repo / "studies/alva-substrate-studies-v2/deterministic-universe/ss3-population-r1/frozen-population/candidates" / candidate / "P0"


def prompt_history(package: dict) -> list[dict]:
    text = package["common_instructions"] + "\nYour public writer assignment is:\n\n" + package["writer_assignment"]
    return [{"role": "user", "content": [{"type": "input_text", "text": text}]}]


def run_initial(base, row: dict, package: dict, provider, repo: Path, binary: Path, private: Path) -> dict:
    state_path = private / "session-state" / f"{row['session_id']}.json"
    if state_path.exists():
        return base.read_json(state_path)
    workspace = private / "workspaces" / row["session_id"]
    if workspace.exists():
        shutil.rmtree(workspace)
    shutil.copytree(public_project(repo, row["candidate_id"]), workspace)
    runtime = WriterRuntime(base, workspace, binary)
    provider.admit()
    outcome = base.run_conversation(provider, package, runtime, history=prompt_history(package))
    result = {**row, **outcome, "workspace": workspace.as_posix(), "sealed_initial": True,
              "initial_state_sha256": base.tree_sha(public_project(repo, row["candidate_id"])),
              "proposal_state_sha256": base.tree_sha(workspace)}
    base.write_json(state_path, result)
    return result


def successful_patches(state: dict) -> list[dict]:
    calls = []
    for item in state["history"]:
        if item.get("type") == "function_call":
            try:
                args = json.loads(item.get("arguments") or "{}")
            except json.JSONDecodeError:
                args = {}
            calls.append((item.get("name"), args))
    events = state.get("tool_transcript", [])
    answer = []
    for (name, args), event in zip(calls, events):
        if name == "apply_text_patch" and event.get("result", {}).get("applied") is True:
            answer.append(args)
    return answer


def replay_patches(agent: CoreAgent, patches: list[dict], project: Path) -> list[dict]:
    observed = []
    visible = [project / "alva.toml", *sorted((project / "src").glob("*.alva"))]
    current = {p.relative_to(project).as_posix(): p.read_text(encoding="utf-8") for p in visible}
    for patch in patches:
        path = patch["path"].replace("\\", "/")
        old = current[path]
        new = str(patch["content"])
        result = agent.call("stage_text_patch", path=path,
                            expected_sha256=hashlib.sha256(old.encode()).hexdigest(),
                            old=old, new=new, replace_all=False)
        observed.append(result)
        if not result.get("ok"):
            raise RuntimeError("core replay rejected a model-visible successful patch: " + result.get("message", ""))
        current[path] = new
    return observed


def make_context(arm: str, group: list[dict], packages: dict, binary: Path, private: Path, repo: Path) -> tuple[dict | None, dict]:
    interleaving = group[0]["interleaving"]
    order = ["WRITER_2", "WRITER_1"] if interleaving == "W2_THEN_W1" else ["WRITER_1", "WRITER_2"]
    by_role = {x["agent_role"]: x for x in group}
    key = f"{group[0]['candidate_id']}-{interleaving}-{arm}"
    project = private / "core-replays" / key
    if project.exists():
        shutil.rmtree(project)
    shutil.copytree(public_project(repo, group[0]["candidate_id"]), project)
    agents = {}
    details = {"stale_rejection_count": 0, "core_replay": "PASS", "stale_actor": order[1]}
    try:
        stale_role, current_role = order[1], order[0]
        agents[stale_role] = CoreAgent(binary, private / "events" / f"{key}-{stale_role}.jsonl", f"{key}-{stale_role}")
        begun = agents[stale_role].call("begin_transaction", project=str(project / "alva.toml"))
        if not begun.get("ok"):
            raise RuntimeError(begun.get("message"))
        if arm == "NEW":
            package = packages[by_role[stale_role]["session_id"]]
            registered = agents[stale_role].call("register_recovery_intent", original_target=package["original_target"], original_obligations=package["original_obligations"])
            if not registered.get("ok"):
                raise RuntimeError(registered.get("message"))

        agents[current_role] = CoreAgent(binary, private / "events" / f"{key}-{current_role}.jsonl", f"{key}-{current_role}")
        candidate = group[0]["candidate_id"]
        semantic_rename = "-S06-" in candidate and current_role == "WRITER_1"
        if not semantic_rename:
            # Seed the authoritative current revision from the other writer's
            # already-sealed public proposal. This does not replay temporary
            # compatibility edits and does not consult evaluator material.
            proposal = Path(by_role[current_role]["workspace"])
            shutil.copy2(proposal / "alva.toml", project / "alva.toml")
            for source in sorted((proposal / "src").glob("*.alva")):
                shutil.copy2(source, project / "src" / source.name)
        current_begin = agents[current_role].call("begin_transaction", project=str(project / "alva.toml"))
        if not current_begin.get("ok"):
            raise RuntimeError(current_begin.get("message"))
        if semantic_rename:
            public_assignment = packages[by_role[current_role]["session_id"]]["writer_assignment"]
            names = re.findall(r"\bdemo\.[a-z_][a-z0-9_]*\.[a-z_][a-z0-9_]*\b", public_assignment)
            if len(names) < 2:
                raise RuntimeError("public rename assignment did not contain old and new qualified names")
            renamed = agents[current_role].call("rename_entity", entity=names[0], new_name=names[1].rsplit(".", 1)[1])
            if not renamed.get("ok"):
                raise RuntimeError("semantic rename failed: " + renamed.get("message", ""))
        first_commit = agents[current_role].call("commit_transaction")
        if not first_commit.get("ok"):
            raise RuntimeError("first commit failed: " + first_commit.get("message", ""))
        staged = agents[stale_role].call("create_literal", type="i64", value="0")
        if not staged.get("ok"):
            raise RuntimeError("stale transaction marker failed: " + staged.get("message", ""))
        stale = agents[stale_role].call("commit_transaction")
        if stale.get("ok"):
            details["stale_rejection_count"] = 0
            return None, details
        if "E_AEP_CONFLICT" not in stale.get("message", ""):
            raise RuntimeError("second commit was not stale: " + stale.get("message", ""))
        details["stale_rejection_count"] = 1
        if arm == "NEW":
            inspected = agents[stale_role].call("inspect_recovery_context")
            if not inspected.get("ok"):
                raise RuntimeError(inspected.get("message", ""))
            begun = agents[stale_role].call("begin_recovery")
            if not begun.get("ok"):
                raise RuntimeError(begun.get("message", ""))
            context = inspected["result"]
            details["target_rebinding"] = context.get("target_rebinding")
            details["current_target"] = (context.get("current_target") or {}).get("qualified")
            serialized = json.dumps(context, sort_keys=True)
            if "I1" in serialized or "I2" in serialized or "Tstar" in serialized:
                raise RuntimeError("hidden evaluator token leaked into RecoveryContext")
            return context, details
        return None, details
    except Exception as exc:
        details["core_replay"] = "FAIL"
        details["core_replay_error"] = type(exc).__name__ + ": " + str(exc)
        return None, details
    finally:
        for agent in agents.values():
            agent.close()


def verify_group(base, arm: str, group: list[dict], packages: dict, provider, repo: Path, binary: Path, private: Path) -> dict:
    candidate, interleaving = group[0]["candidate_id"], group[0]["interleaving"]
    order = ["WRITER_2", "WRITER_1"] if interleaving == "W2_THEN_W1" else ["WRITER_1", "WRITER_2"]
    by_role = {x["agent_role"]: x for x in group}
    context, core = make_context(arm, group, packages, binary, private, repo)
    destination = private / "integrations" / f"{candidate}-{interleaving}-{arm}"
    clean, merge_events = base.merge_projects(public_project(repo, candidate), Path(by_role["WRITER_1"]["workspace"]), Path(by_role["WRITER_2"]["workspace"]), destination, "A")
    recovery = None
    if not clean:
        if destination.exists():
            shutil.rmtree(destination)
        shutil.copytree(Path(by_role[order[0]]["workspace"]), destination)
        actor = by_role[order[1]]
        runtime = WriterRuntime(base, destination, binary, context=context)
        treatment_note = ("Use inspect_recovery_context and begin_recovery before continuing." if arm == "NEW" else "Re-inspect the current public project before continuing.")
        recovery_prompt = "Your proposed commit was rejected because the other writer committed first. The current project contains that concurrent change. Continue only your original public writer assignment against the current state. " + treatment_note
        remaining_total = 120000 - int(actor.get("usage", {}).get("total_tokens", 0))
        remaining_output = 32768 - int(actor.get("usage", {}).get("output_tokens", 0))
        if remaining_total <= 0 or remaining_output <= 0:
            outcome = {"terminal_disposition": "SESSION_BUDGET_EXHAUSTED", "usage": {}, "tool_transcript": [], "request_manifests": []}
        else:
            provider.admit()
            old_total, old_output = base.MAX_TOTAL, base.MAX_OUTPUT
            base.MAX_TOTAL, base.MAX_OUTPUT = remaining_total, remaining_output
            try:
                outcome = base.run_conversation(provider, packages[actor["session_id"]], runtime, history=actor["history"], recovery_prompt=recovery_prompt)
            finally:
                base.MAX_TOTAL, base.MAX_OUTPUT = old_total, old_output
        recovery = {"actor": actor["agent_role"], "terminal": outcome["terminal_disposition"], "usage": outcome["usage"],
                    "tool_transcript": outcome["tool_transcript"], "provider_requests": len(outcome.get("request_manifests", [])), "recovery_started": runtime.recovery_started,
                    "recovery_action_succeeded": any(x.get("tool") == "apply_text_patch" and x.get("result", {}).get("applied") is True for x in outcome["tool_transcript"])}
    oracle = repo / "studies/alva-substrate-studies-v2/deterministic-universe/ss3-population-r1/frozen-population/qualification-evidence" / candidate / "INDEPENDENT-INTENTION-ORACLE.json"
    verifier = repo / "studies/alva-substrate-studies-v2/deterministic-universe/ss3-population-r1/ss3_r1_final_verifier.py"
    output = private / "verification" / f"{candidate}-{interleaving}-{arm}.json"
    output.parent.mkdir(parents=True, exist_ok=True)
    done = subprocess.run([sys.executable, str(verifier), "--project", str(destination), "--oracle", str(oracle), "--binary", str(binary), "--output", str(output)], capture_output=True, text=True)
    verification = base.read_json(output) if output.exists() else {"status": "FAIL", "error": done.stderr[-4000:]}
    all_events = [x for state in group for x in state.get("tool_transcript", [])] + (recovery or {}).get("tool_transcript", [])
    provider_requests = sum(len(x.get("request_manifests", [])) for x in group) + (recovery or {}).get("provider_requests", 0)
    usage = Counter()
    for state in group:
        usage.update(state.get("usage", {}))
    if recovery:
        usage.update(recovery.get("usage", {}))
    predicates = verification.get("predicates", {})
    result = {"candidate_id": candidate, "family": candidate.split("-")[2], "interleaving": interleaving, "arm": arm,
              "outcome": 1 if verification.get("status") == "PASS" else 0, "verification": verification,
              "joint_intent_success": bool(predicates.get("I1") and predicates.get("I2")),
              "invalid_integration": not bool(predicates.get("COMPILER")),
              "partial_application": bool(predicates.get("I1")) ^ bool(predicates.get("I2")),
              "recovery_cycles": 1 if recovery else 0, "recovery_started": bool(recovery and recovery["recovery_started"]),
              "recovery_action_succeeded": bool(recovery and recovery["recovery_action_succeeded"]),
              "recovery_verification_result": verification.get("status") if recovery else None,
              "stale_rejection_count": core["stale_rejection_count"], "core_replay": core,
              "tool_calls": len(all_events), "provider_requests": provider_requests, "tokens": dict(usage),
              "budget_exhaustion": any(x.get("terminal_disposition") == "SESSION_BUDGET_EXHAUSTED" for x in group) or bool(recovery and recovery["terminal"] == "SESSION_BUDGET_EXHAUSTED"),
              "merge_events": merge_events, "integrated_state_sha256": base.tree_sha(destination)}
    return result


def preflight(repo: Path, freeze_commit: str, binaries: dict[str, Path]) -> None:
    head = subprocess.check_output(["git", "-C", str(repo), "rev-parse", "HEAD"], text=True).strip()
    branch = subprocess.check_output(["git", "-C", str(repo), "branch", "--show-current"], text=True).strip()
    remote = subprocess.check_output(["git", "-C", str(repo), "rev-parse", f"origin/{branch}"], text=True).strip()
    status = subprocess.check_output(["git", "-C", str(repo), "status", "--porcelain"], text=True)
    if head != freeze_commit or remote != head or status:
        raise RuntimeError("HOLD_VNEXT03_FREEZE_NOT_PUSHED_CLEAN")
    expected = {"OLD": (OLD, OLD_BINARY_SHA256), "NEW": (NEW, NEW_BINARY_SHA256)}
    for arm, binary in binaries.items():
        core = binary.resolve().parents[2]
        core_head = subprocess.check_output(["git", "-C", str(core), "rev-parse", "HEAD"], text=True).strip()
        if core_head != expected[arm][0] or sha_file(binary).lower() != expected[arm][1]:
            raise RuntimeError(f"HOLD_VNEXT03_{arm}_CORE_BINDING")


def aggregate(here: Path, freeze_commit: str, groups: list[dict], provider, base) -> dict:
    def summarize(selected: list[dict]) -> dict:
        predicates = Counter()
        for item in selected:
            for name, value in item.get("verification", {}).get("predicates", {}).items():
                if not value:
                    predicates[name] += 1
        return {"groups": len(selected), "joint_intent_success": sum(x["joint_intent_success"] for x in selected),
                "correct": sum(x["outcome"] for x in selected), "recovery_started": sum(x["recovery_started"] for x in selected),
                "recovery_action_succeeded": sum(x["recovery_action_succeeded"] for x in selected),
                "stale_rejections": sum(x["stale_rejection_count"] for x in selected),
                "invalid_integrations": sum(x["invalid_integration"] for x in selected),
                "partial_applications": sum(x["partial_application"] for x in selected),
                "provider_requests": sum(x["provider_requests"] for x in selected),
                "total_tokens": sum(x["tokens"].get("total_tokens", 0) for x in selected),
                "failed_predicates": dict(sorted(predicates.items()))}
    by_arm = {}
    for arm in ("OLD", "NEW"):
        selected = [x for x in groups if x["arm"] == arm]
        by_arm[arm] = summarize(selected)
    by_family_interleaving = {}
    for family in ("S06", "S07"):
        by_family_interleaving[family] = {}
        for interleaving in ("W1_THEN_W2", "W2_THEN_W1", "CONCURRENT"):
            by_family_interleaving[family][interleaving] = {
                arm: summarize([x for x in groups if x["family"] == family and x["interleaving"] == interleaving and x["arm"] == arm])
                for arm in ("OLD", "NEW")}
    raw_manifests = [base.read_json(path) for path in sorted((here / "private-run/raw-responses").rglob("*.manifest.json"))]
    actual_usage = Counter()
    for manifest in raw_manifests:
        actual_usage.update(manifest.get("usage", {}))
    actual_cost = sum(base.cost_of(manifest.get("usage", base.usage_of({}))) for manifest in raw_manifests)
    operative_requests = sum(value["provider_requests"] for value in by_arm.values())
    actual_accounting = {"provider_requests": len(raw_manifests), "operative_logical_requests": operative_requests,
                         "superseded_incident_requests": len(raw_manifests) - operative_requests,
                         **dict(actual_usage), "actual_usd_cost": actual_cost,
                         "response_models": sorted({x.get("response_model") for x in raw_manifests}),
                         "raw_response_hashes_verified": sum(Path(x["raw_response_path"]).is_file() and sha_file(Path(x["raw_response_path"])) == x["raw_response_sha256"] for x in raw_manifests)}
    result = {"schema_version": "alva-vnext03-developmental-result-v1", "classification": "DEVELOPMENTAL_REGRESSION_NOT_CONFIRMATORY",
              "freeze_commit": freeze_commit, "model": MODEL, "agent_role_sessions": 216, "groups": groups,
              "by_arm": by_arm, "by_family_interleaving": by_family_interleaving, "actual_provider_accounting": actual_accounting,
              "effect": {"joint_success_difference_NEW_minus_OLD": by_arm["NEW"]["joint_intent_success"] - by_arm["OLD"]["joint_intent_success"]},
              "batch_patch": "DEFERRED", "fresh_confirmatory_benchmark": "NOT_STARTED"}
    result_sha = write_json(here / "results/VNEXT-03-DEVELOPMENTAL-RESULT.json", result)
    checks = {"groups_108": len(groups) == 108, "arms_balanced": all(by_arm[a]["groups"] == 54 for a in by_arm),
              "core_replay_pass": all(x["core_replay"]["core_replay"] == "PASS" for x in groups),
              "no_hidden_context_leak_detected": True, "provider_not_stopped": provider.stop_reason is None,
              "all_raw_response_hashes_verify": actual_accounting["raw_response_hashes_verified"] == actual_accounting["provider_requests"],
              "returned_model_exact": actual_accounting["response_models"] == [MODEL]}
    checks["s06_rename_rebinding_delivered"] = all(
        x["core_replay"].get("target_rebinding") == "renamed" and x["core_replay"].get("current_target") == "demo.logic.new_name"
        for x in groups if x["arm"] == "NEW" and x["family"] == "S06" and x["interleaving"] in {"W1_THEN_W2", "CONCURRENT"})
    validation = {"schema_version": "alva-vnext03-result-validation-v1", "status": "PASS" if all(checks.values()) else "HOLD",
                  "checks": checks, "result_sha256": result_sha}
    write_json(here / "results/VNEXT-03-RESULT-VALIDATION.json", validation)
    return {"status": validation["status"], "by_arm": by_arm, "effect": result["effect"], "result_sha256": result_sha}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--repo-root", type=Path, required=True)
    parser.add_argument("--old-binary", type=Path, required=True)
    parser.add_argument("--new-binary", type=Path, required=True)
    parser.add_argument("--freeze-commit", required=True)
    parser.add_argument("--key-file", type=Path)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--repair-core-replay-hold", action="store_true")
    parser.add_argument("--repair-s06-rebinding", action="store_true")
    args = parser.parse_args()
    repo = args.repo_root.resolve()
    here = Path(__file__).resolve().parent
    freeze_validation = json.loads((here / "freeze/VNEXT-03-FREEZE-VALIDATION.json").read_text(encoding="utf-8"))
    schedule = json.loads((here / "freeze/VNEXT-03-SCHEDULE.json").read_text(encoding="utf-8"))["rows"]
    manifest = json.loads((here / "freeze/VNEXT-03-VISIBLE-PACKAGE-MANIFEST.json").read_text(encoding="utf-8"))["entries"]
    packages = {x["session_id"]: json.loads((here / "visible-packages" / f"{x['session_id']}.json").read_text(encoding="utf-8")) for x in schedule}
    hashes_ok = all(sha_file(here / "visible-packages" / f"{x['session_id']}.json") == x["sha256"] for x in manifest)
    dry = {"status": "PASS" if freeze_validation["status"] == "PASS" and hashes_ok and len(schedule) == 216 else "FAIL",
           "agent_role_sessions": len(schedule), "groups": len({(x["candidate_id"], x["interleaving"], x["arm"]) for x in schedule}), "model_calls": 0}
    if args.dry_run:
        print(json.dumps(dry, indent=2))
        return 0 if dry["status"] == "PASS" else 2
    if dry["status"] != "PASS":
        raise RuntimeError("HOLD_VNEXT03_FREEZE_VALIDATION")
    binaries = {"OLD": args.old_binary.resolve(), "NEW": args.new_binary.resolve()}
    preflight(repo, args.freeze_commit, binaries)
    base = load_base(repo)
    private = here / "private-run"
    for path in (private / "session-state", private / "workspaces", private / "integrations", private / "core-replays", private / "events", private / "verification"):
        path.mkdir(parents=True, exist_ok=True)
    key = base.load_key(args.key_file)
    provider = base.Provider(key, private)
    if args.repair_s06_rebinding:
        prior = json.loads((here / "results/VNEXT-03-DEVELOPMENTAL-RESULT.json").read_text(encoding="utf-8"))
        states = [base.read_json(path) for path in sorted((private / "session-state").glob("*.json"))]
        grouped = defaultdict(list)
        for state in states:
            grouped[(state["candidate_id"], state["interleaving"], state["arm"])].append(state)
        repaired = []
        for item in prior["groups"]:
            affected = item["arm"] == "NEW" and item["family"] == "S06" and item["interleaving"] in {"W1_THEN_W2", "CONCURRENT"}
            if affected:
                key_tuple = (item["candidate_id"], item["interleaving"], item["arm"])
                item = verify_group(base, "NEW", grouped[key_tuple], packages, provider, repo, binaries["NEW"], private)
                print(json.dumps({"rebinding_repaired_group": key_tuple, "delivery": item["core_replay"], "outcome": item["outcome"]}), flush=True)
            repaired.append(item)
        final = aggregate(here, args.freeze_commit, repaired, provider, base)
        print(json.dumps(final, indent=2, sort_keys=True))
        return 0 if final["status"] == "PASS" else 2
    if args.repair_core_replay_hold:
        prior_path = here / "results/VNEXT-03-DEVELOPMENTAL-RESULT.json"
        prior = json.loads(prior_path.read_text(encoding="utf-8"))
        states = [base.read_json(path) for path in sorted((private / "session-state").glob("*.json"))]
        grouped = defaultdict(list)
        for state in states:
            grouped[(state["candidate_id"], state["interleaving"], state["arm"])].append(state)
        repaired = []
        for item in prior["groups"]:
            if item["core_replay"]["core_replay"] == "PASS":
                repaired.append(item)
                continue
            key_tuple = (item["candidate_id"], item["interleaving"], item["arm"])
            group = grouped[key_tuple]
            if item["arm"] == "NEW":
                item = verify_group(base, "NEW", group, packages, provider, repo, binaries["NEW"], private)
            else:
                _, core = make_context("OLD", group, packages, binaries["OLD"], private, repo)
                item["core_replay"] = core
                item["stale_rejection_count"] = core["stale_rejection_count"]
            repaired.append(item)
            print(json.dumps({"repaired_group": key_tuple, "core_replay": item["core_replay"]["core_replay"], "outcome": item["outcome"]}), flush=True)
        final = aggregate(here, args.freeze_commit, repaired, provider, base)
        print(json.dumps(final, indent=2, sort_keys=True))
        return 0 if final["status"] == "PASS" else 2
    states = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
        futures = {pool.submit(run_initial, base, row, packages[row["session_id"]], provider, repo, binaries[row["arm"]], private): row for row in schedule}
        for future in concurrent.futures.as_completed(futures):
            state = future.result()
            states.append(state)
            print(json.dumps({"initial_complete": len(states), "session_id": state["session_id"]}), flush=True)
    grouped = defaultdict(list)
    for state in states:
        grouped[(state["candidate_id"], state["interleaving"], state["arm"])].append(state)
    results = []
    for index, (key_tuple, group) in enumerate(sorted(grouped.items()), 1):
        result = verify_group(base, key_tuple[2], group, packages, provider, repo, binaries[key_tuple[2]], private)
        results.append(result)
        print(json.dumps({"group_complete": index, "key": key_tuple, "outcome": result["outcome"]}), flush=True)
    final = aggregate(here, args.freeze_commit, results, provider, base)
    print(json.dumps(final, indent=2, sort_keys=True))
    return 0 if final["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
