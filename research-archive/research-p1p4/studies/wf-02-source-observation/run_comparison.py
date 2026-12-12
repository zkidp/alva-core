"""Fixed 12-slot Responses execution. No retries, replacement runs or model SDK."""
import argparse
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
import urllib.request
import urllib.error
from datetime import datetime, timezone
import evaluation
from sandbox import Sandbox

HERE = Path(__file__).resolve().parent


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def save(path, data):
    with Path(path).open("x", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def usage(response):
    u = response.get("usage")
    if not isinstance(u, dict):
        raise ValueError("USAGE_MISSING")
    names = ("input_tokens", "output_tokens", "total_tokens")
    if any(type(u.get(n)) is not int or u[n] < 0 for n in names) or u[names[0]] + u[names[1]] != u[names[2]]:
        raise ValueError("USAGE_INCONSISTENT")
    cached = u.get("input_tokens_details", {}).get("cached_tokens", 0)
    if type(cached) is not int or not 0 <= cached <= u["input_tokens"]:
        raise ValueError("CACHED_USAGE_INCONSISTENT")
    return {**{n: u[n] for n in names}, "cached_input_tokens": cached}


def tools_for(module, arm):
    tools = []
    for name, args in module.COMMON.items():
        props = {k: {"type": "integer" if k in ("start_line", "line_count") else "string", "description": v}
                 for k, v in args.items()}
        required = [k for k in props if k not in ("start_line", "line_count")]
        tools.append({"type": "function", "name": name, "description": f"Source workbench {name}. Source revisions must be current.",
                      "parameters": {"type": "object", "properties": props, "required": required, "additionalProperties": False}, "strict": False})
    if arm == "T+V":
        tools.append({"type": "function", "name": "observe", "description": "Optional read-only semantic observation of this exact source revision. No mutation or AIR commit.",
                      "parameters": {"type": "object", "properties": {"revision": {"type": "string"},
                          "view": {"type": "string", "enum": list(module.VIEWS)},
                          "args": {"type": "object", "properties": {k: {"type": "string"} for k in ("name", "kind", "module", "function")}, "additionalProperties": False}},
                                     "required": ["revision", "view", "args"], "additionalProperties": False}, "strict": False})
    for name, description in (("submit_impact", "Before the first edit, record your initial impact assessment after inspection. One initial record only."),
                               ("finish", "End this run. Independent host verification determines correctness, not your declaration.")):
        tools.append({"type": "function", "name": name, "description": description,
                      "parameters": {"type": "object", "properties": {"text": {"type": "string"}}, "required": ["text"], "additionalProperties": False}, "strict": False})
    return tools


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args]).decode().strip()


def export_source(core, destination, commit):
    names = git(core, "ls-tree", "-r", "--name-only", commit, "examples/build_system").splitlines()
    for name in names:
        path = destination / Path(name).relative_to("examples/build_system")
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(subprocess.check_output(["git", "-C", str(core), "show", f"{commit}:{name}"]))


def run_slot(slot, root, core, binary, module, config, key):
    folder = root / slot["id"]
    folder.mkdir()  # Never resume/overwrite/retry a slot.
    project = folder / "source"
    project.mkdir()
    export_source(core, project, config["application_commit"])
    shutil.copyfile(HERE/"TASKS.md", project/"TASKS.md")
    shutil.copyfile(HERE/"acceptance.py", project/"tests/wf02_acceptance.py")
    trusted = folder / "trusted"
    trusted.mkdir()
    shutil.copyfile(HERE/"acceptance.py", trusted/"acceptance.py")
    for name in ("build_cases.py", "config_cases.py"):
        shutil.copyfile(project/"tests"/name, trusted/name)
    start = time.monotonic()
    isolation = Sandbox(project, binary, [folder/"build", folder/"final-build"], trusted, folder/"cargo")
    host = module.Workbench(project, binary, slot["arm"], folder/"build", trusted/"acceptance.py", slot["task"])
    original_command = host.command
    host.command = lambda args, cwd=None: original_command(isolation.wrap(args), cwd)
    setup_seconds = time.monotonic() - start
    initial = host.snapshot()[0]
    metrics = {"requests": 0, "tool_calls": 0, "observations": 0, "edits": 0,
               "input_tokens": 0, "output_tokens": 0, "cached_input_tokens": 0, "total_tokens": 0,
               "source_bytes": 0, "diagnostic_bytes": 0, "observation_bytes": 0,
               "host_wall_seconds": 0., "host_cpu_seconds": 0., "child_cpu_seconds": 0.}
    impact = None
    status = "REQUEST_CAP"
    history = [{"role": "system", "content": (HERE/"SYSTEM-PROMPT.txt").read_text()},
               {"role": "user", "content": f"Implement {slot['task']} from TASKS.md. Start from source revision {initial}. Read the public requirements and tests. Do not solve the other tasks. Work only through your supplied tools."}]
    tools = tools_for(module, slot["arm"])
    save(folder/"identity.json", {**slot, "initial_revision": initial, "started_at": datetime.now(timezone.utc).isoformat(),
                                 "compiler_sha256": sha(binary), "tools": tools})
    seen = set()
    usage_unknown = False
    for ordinal in range(1, config["max_requests"] + 1):
        if time.monotonic() - start >= config["wall_seconds"]:
            status = "WALL_CAP"; break
        if metrics["tool_calls"] >= config["max_tool_calls"]:
            status = "TOOL_CAP"; break
        body = {"model": config["model"], "reasoning": {"effort": config["reasoning"]},
                "input": history, "tools": tools, "parallel_tool_calls": False, "store": False,
                "stream": False, "background": False, "truncation": "disabled",
                "include": ["reasoning.encrypted_content"], "max_output_tokens": config["max_output_tokens"]}
        wire = json.dumps(body, ensure_ascii=False).encode()
        # Explicit conservative admission proxy, not a claim that bytes=tokens.
        reserve = len(wire) + config["input_reserve_overhead"] + config["max_output_tokens"]
        if len(wire) > config["max_request_bytes"] or metrics["total_tokens"] + reserve > config["total_token_admission"]:
            status = "TOKEN_ADMISSION_CAP"; break
        save(folder/f"request-{ordinal:02d}.json", body)
        metrics["requests"] += 1
        req = urllib.request.Request(config["endpoint"], data=wire,
                                     headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
        tick = time.monotonic()
        try:
            with urllib.request.urlopen(req, timeout=min(config["request_timeout"], config["wall_seconds"]-(time.monotonic()-start))) as response:
                raw = response.read()
            (folder/f"response-{ordinal:02d}.json").write_bytes(raw)
            response = json.loads(raw)
            u = usage(response)
            for k, v in u.items(): metrics[k] += v
        except Exception as e:
            usage_unknown = True
            error = {"error_type": type(e).__name__, "message": str(e), "wall_seconds": time.monotonic()-tick}
            if isinstance(e, urllib.error.HTTPError):
                error["http_status"] = e.code
                (folder/f"http-error-{ordinal:02d}.bin").write_bytes(e.read())
            save(folder/f"error-{ordinal:02d}.json", error)
            status = "PROVIDER_OR_USAGE_HOLD"; break
        save(folder/f"request-accounting-{ordinal:02d}.json", {"usage": u, "wall_seconds": time.monotonic()-tick, "wire_bytes": len(wire), "admission_proxy": reserve})
        if response.get("status") != "completed":
            status = "MODEL_RESPONSE_INCOMPLETE"; break
        if not str(response.get("model", "")).startswith(config["model"]):
            status = "MODEL_IDENTITY_HOLD"; break
        history.extend(copy.deepcopy(response["output"]))
        calls = [item for item in response["output"] if item.get("type") == "function_call"]
        if not calls:
            status = "MODEL_STOP"; break
        for index, call in enumerate(calls):
            if metrics["tool_calls"] >= config["max_tool_calls"] or time.monotonic()-start >= config["wall_seconds"]:
                status = "ACTION_CAP"; break
            cid, name = call["call_id"], call["name"]
            if cid in seen:
                status = "DUPLICATE_CALL_HOLD"; break
            seen.add(cid)
            metrics["tool_calls"] += 1
            try:
                args = json.loads(call["arguments"])
                if not isinstance(args, dict): raise ValueError("arguments must be object")
                if name == "submit_impact":
                    if impact is not None or metrics["edits"]:
                        answer = {"ok": False, "error": "INITIAL_IMPACT_ALREADY_FIXED"}
                    else:
                        impact = str(args["text"])
                        save(folder/"initial-impact.json", {"text": impact, "request": ordinal, "tool_index": metrics["tool_calls"], "revision": host.snapshot()[0]})
                        answer = {"ok": True}
                elif name == "finish":
                    answer = {"ok": True}; status = "MODEL_FINISHED"
                elif name == "edit" and impact is None:
                    answer = {"ok": False, "error": "SUBMIT_INITIAL_IMPACT_BEFORE_EDIT"}
                else:
                    answer = host.handle({"tool": name, **args})
                    a = answer.get("accounting", {})
                    for k in ("host_cpu_seconds", "child_cpu_seconds"):
                        metrics[k] += a.get(k, 0.)
                    metrics["host_wall_seconds"] += a.get("wall_seconds", 0.)
                    if name == "edit" and answer["ok"]: metrics["edits"] += 1
                    if name == "observe": metrics["observations"] += 1
                rendered = json.dumps(answer, ensure_ascii=False)
                bucket = "source_bytes" if name in ("read", "search") else "observation_bytes" if name == "observe" else "diagnostic_bytes" if name in ("check", "build", "test") else None
                if bucket: metrics[bucket] += len(rendered.encode())
            except Exception as e:
                answer = {"ok": False, "error": type(e).__name__ + ": " + str(e)}
                rendered = json.dumps(answer)
            save(folder/f"tool-{ordinal:02d}-{index:02d}.json", {"call": call, "response": answer, "delivered_utf8_bytes": len(rendered.encode())})
            history.append({"type": "function_call_output", "call_id": cid, "output": rendered})
            if status == "MODEL_FINISHED": break
        if status in ("MODEL_FINISHED", "ACTION_CAP", "DUPLICATE_CALL_HOLD"): break
    verification_start = time.monotonic()
    result = evaluation.evaluate(binary, project, folder/"final-build", slot["task"], trusted, isolation.wrap)
    verification_seconds = time.monotonic() - verification_start
    save(folder/"final-verification.json", result)
    final_revision = host.snapshot()[0]
    summary = {**slot, "disposition": status, "initial_revision": initial, "final_revision": final_revision,
               "verification": result["status"], "regressions": {k: v["status"] for k,v in result["tests"].items()},
               "metrics": metrics, "wall_seconds": time.monotonic()-start,
               "setup_wall_seconds": setup_seconds, "final_verification_wall_seconds": verification_seconds,
               "initial_impact": impact, "human_help": "NONE_DURING_RUN", "usage_unknown": usage_unknown,
               "transactional_text_edits": 0, "semantic_mutations": 0}
    save(folder/"summary.json", summary)
    return summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--core", required=True)
    ap.add_argument("--binary", required=True)
    ap.add_argument("--credential-file", required=True)
    ap.add_argument("--evidence", required=True)
    args = ap.parse_args()
    core = Path(args.core)
    config = json.loads((HERE/"EXECUTION-CONFIG.json").read_text())
    assert sha(args.binary) == config["binary_sha256"]
    assert git(core, "rev-parse", "HEAD") == config["core_commit"]
    for repo in (core, HERE):
        assert not git(repo, "status", "--porcelain"), "worktree not clean"
        assert git(repo, "rev-parse", "HEAD") == git(repo, "rev-parse", "@{upstream}"), "origin mismatch"
    for path, digest in config["bindings"].items():
        target = core/path[5:] if path.startswith("core:") else HERE/path
        assert sha(target) == digest, path
    key = re.search(r"sk-[A-Za-z0-9_-]+", Path(args.credential_file).read_text()).group()
    root = Path(args.evidence)
    root.mkdir(mode=0o700)  # Fresh wave; no automatic resume.
    spec = importlib.util.spec_from_file_location("workbench", core/"scripts/source_workbench.py")
    module = importlib.util.module_from_spec(spec); spec.loader.exec_module(module)
    save(root/"preflight.json", {"research_commit": git(HERE, "rev-parse", "HEAD"), "config": config,
                               "core_origin_equal": True, "research_origin_equal": True})
    summaries = []
    for slot in config["schedule"]:
        print("START", slot["id"], flush=True)
        r = run_slot(slot, root, core, args.binary, module, config, key)
        summaries.append(r)
        print("END", slot["id"], r["disposition"], r["verification"], r["metrics"], flush=True)
        if "HOLD" in r["disposition"] or "HOLD" in r["verification"]:
            break
    save(root/"wave-summary.json", {"runs": summaries, "unstarted": config["schedule"][len(summaries):]})


if __name__ == "__main__":
    main()
