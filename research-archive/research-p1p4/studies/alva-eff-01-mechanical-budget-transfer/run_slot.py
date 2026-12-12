from __future__ import annotations

import argparse
import copy
import hashlib
import importlib.util
import json
import re
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


R = load_module("eff01_runtime", HERE / "eff_runtime.py")
D = load_module("eff01_drain", HERE.parent / "cl-pilot-01-host-repair-01" / "host_repair.py")
B = load_module("eff01_budget", HERE.parent / "wf-02-common-workflow-repair" / "budget.py")
G = load_module("eff01_guard", HERE.parent / "alva-next-03-stale-attribution-signature-qualification" / "revision_guard.py")
SYSTEM = HERE.parent / "alva-next-03-stale-attribution-signature-qualification" / "SYSTEM-PROMPT.txt"


def save(path, value):
    with Path(path).open("x", encoding="utf-8", newline="\n") as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write("\n")


def usage(response):
    value = response.get("usage")
    details = (value or {}).get("input_tokens_details") or {}
    if not isinstance(value, dict) or any(type(value.get(key)) is not int for key in ["input_tokens", "output_tokens", "total_tokens"]):
        raise RuntimeError("USAGE_MISSING")
    return {"input": value["input_tokens"], "cached": details.get("cached_tokens", 0), "output": value["output_tokens"], "total": value["total_tokens"]}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--private-root", type=Path, required=True)
    parser.add_argument("--credential-file", type=Path, required=True)
    parser.add_argument("--slot", type=int, required=True)
    args = parser.parse_args()
    schedule = json.loads((HERE / "SCHEDULE.json").read_text(encoding="utf-8"))["schedule"]
    position = next(row for row in schedule if row["slot"] == args.slot)
    config = json.loads((HERE / "MODEL-PROVIDER-BINDING.json").read_text(encoding="utf-8"))
    key = re.search(r"sk-[A-Za-z0-9_-]+", args.credential_file.read_text(encoding="utf-8")).group()
    task = args.private_root / "tasks" / position["task_id"]
    evidence = args.private_root / "evidence" / f"slot-{args.slot:02}-{position['task_id']}-{position['arm']}"
    evidence.mkdir(parents=True)
    host = R.Host(task / "baseline", evidence / "workspace", task / "PUBLIC.py", task / "HIDDEN.py", task / "REGRESSION.py", position["arm"])
    tools = host.tools()
    history = [{"role": "system", "content": SYSTEM.read_text(encoding="utf-8")}, {"role": "user", "content": (task / "PUBLIC-TASK.txt").read_text(encoding="utf-8") + f"\nInitial source revision: {host.revision}\n"}]
    limits = config["limits"]
    metrics = {"generation_requests": 0, "input_token_calls": 0, "tool_calls": 0, "accepted_edits": 0, "failed_edits": 0, "first_edit_request": None, "operator_invocation_count": 0, "first_operator_request": None, "manual_text_edits_before_operator": 0, "manual_text_edits_after_operator": 0, "actual_input": 0, "actual_cached": 0, "actual_output": 0, "actual_total": 0, "invalid_revision_formats": 0, "genuine_stale_conflicts": 0}
    save(evidence / "identity.json", {**position, "started": datetime.now(timezone.utc).isoformat(), "initial_revision": host.revision})
    counter = B.InputTokenCounter(config["counter_endpoint"], 1, 30)
    seen = set()
    started = time.monotonic()
    stop = None
    for ordinal in range(1, limits["requests"] + 1):
        body = {"model": config["model"], "reasoning": {"effort": config["reasoning"]}, "input": history, "tools": tools, "parallel_tool_calls": False, "store": False, "stream": False, "background": False, "truncation": "disabled", "include": ["reasoning.encrypted_content"], "max_output_tokens": limits["output"]}
        wire = B.canonical_bytes(body)
        count = counter.count(body, key)
        metrics["input_token_calls"] = counter.external_calls
        save(evidence / f"input-count-{ordinal:02}.json", count)
        admission = B.request_admission(len(wire), count["input_tokens"], metrics["actual_total"], limits["output"], limits["bytes"], limits["tokens"])
        save(evidence / f"admission-{ordinal:02}.json", admission)
        if not admission["admitted"]:
            stop = admission["reasons"][0]
            break
        save(evidence / f"request-{ordinal:02}.json", body)
        metrics["generation_requests"] += 1
        request = urllib.request.Request(config["responses_endpoint"], data=wire, headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
        try:
            with urllib.request.urlopen(request, timeout=limits["timeout"]) as response:
                raw = response.read()
            (evidence / f"response-{ordinal:02}.json").write_bytes(raw)
            parsed = json.loads(raw)
            actual = usage(parsed)
        except urllib.error.HTTPError as error:
            raw = error.read()
            (evidence / f"provider-error-{ordinal:02}.bin").write_bytes(raw)
            stop = "PROVIDER_PROMPT_REJECTED" if error.code == 400 and b"invalid_prompt" in raw else "PROVIDER_HOLD"
            break
        except Exception as error:
            save(evidence / f"provider-error-{ordinal:02}.json", {"type": type(error).__name__, "message": str(error)})
            stop = "PROVIDER_HOLD"
            break
        for key_name in ["input", "cached", "output", "total"]:
            metrics["actual_" + key_name] += actual[key_name]
        save(evidence / f"response-accounting-{ordinal:02}.json", {"usage": actual, "request_sha256": hashlib.sha256(wire).hexdigest(), "response_sha256": hashlib.sha256(raw).hexdigest()})
        if parsed.get("status") == "completed":
            history.extend(copy.deepcopy(parsed.get("output", [])))
        schemas = {tool["name"]: tool["parameters"] for tool in tools}
        def gate():
            if metrics["tool_calls"] >= limits["tools"]:
                return "TOOL_CAP"
            if time.monotonic() - started >= limits["wall"]:
                return "WALL_CAP"
        def dispatch(name, values):
            metrics["tool_calls"] += 1
            answer, terminal = G.dispatch_guarded(host, name, values)
            code = answer.get("error", {}).get("code") if isinstance(answer, dict) else None
            if code == "INVALID_REVISION_FORMAT":
                metrics["invalid_revision_formats"] += 1
            if code == "STALE_REVISION":
                metrics["genuine_stale_conflicts"] += 1
            if name == "change_signature":
                metrics["operator_invocation_count"] += 1
                metrics["first_operator_request"] = metrics["first_operator_request"] or ordinal
                save(evidence / f"operator-{ordinal:02}-{metrics['operator_invocation_count']:02}.json", answer)
            if name == "edit_exact":
                if answer.get("accepted_mutation"):
                    metrics["accepted_edits"] += 1
                    metrics["first_edit_request"] = metrics["first_edit_request"] or ordinal
                    if metrics["operator_invocation_count"]:
                        metrics["manual_text_edits_after_operator"] += 1
                    else:
                        metrics["manual_text_edits_before_operator"] += 1
                else:
                    metrics["failed_edits"] += 1
            return answer, terminal
        drained = D.drain_completed_response(parsed, dispatch, seen, schemas, gate)
        for index, record in enumerate(drained["records"]):
            save(evidence / f"tool-{ordinal:02}-{index:02}.json", record)
            history.append({"type": "function_call_output", "call_id": record["call"]["call_id"], "output": json.dumps(record["response"], sort_keys=True)})
        if drained["stop"]:
            stop = drained["stop"]
            break
        if not drained["records"]:
            stop = "MODEL_STOP"
            break
    if stop is None:
        stop = "MAX_REQUESTS"
    final = host.final()
    invalid = stop in ["PROVIDER_HOLD", "HOST_ADAPTER_EXCEPTION_HOLD"]
    save(evidence / "summary.json", {**position, "stop": stop, "invalid": invalid, "metrics": metrics, "final": final, "initial_revision": R.BASE.revision(task / "baseline"), "final_revision": host.revision, "operator_records": host.operator_records, "wall_seconds": time.monotonic() - started})
    print(json.dumps({"slot": args.slot, "task": position["task_id"], "arm": position["arm"], "stop": stop, "invalid": invalid}))


if __name__ == "__main__":
    main()
