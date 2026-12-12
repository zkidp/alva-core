"""Run the frozen author-informed pilot. Credentials stay in the controller."""
import argparse
import getpass
import hashlib
import itertools
import json
from pathlib import Path
import random
import shlex
import statistics
import sys
import time

import paramiko
from pilot_tasks import TASKS


HERE = Path(__file__).resolve().parent
CORE = HERE.parents[2] / "alva-core"
sys.path.insert(0, str(CORE))
from benchmarks.compact_deepseek.api import API, ProviderFault, totals, usage
from benchmarks.compact_deepseek.runner import bounded_request, model_result


def sha(data):
    return hashlib.sha256(data).hexdigest()


def save(path, data):
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    tmp.replace(path)


class Remote:
    def __init__(self, host, user, root):
        self.root = root
        self.password = getpass.getpass("SSH password: ")
        self.client = paramiko.SSHClient()
        self.client.load_system_host_keys()
        self.client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.client.connect(host, username=user, password=self.password,
                            look_for_keys=False, allow_agent=False, timeout=12)

    def run(self, argv):
        command = "cd " + shlex.quote(self.root) + " && exec env PYTHONDONTWRITEBYTECODE=1 " + shlex.join(argv)
        incoming, output, errors = self.client.exec_command(
            "sudo -S -p '' -u nobody -- sh -c " + shlex.quote(command), timeout=150)
        incoming.write(self.password + "\n")
        incoming.flush()
        return incoming, output, errors

    def identity(self):
        paths = ["alva", "alva-old", "pilot_service.py", "pilot_tasks.py",
                 "integrations/codex/maintenance_host.py", "integrations/codex/maintenance_evaluator.py",
                 "integrations/codex/precommit_scope_guard.py", "integrations/benchmark_runtime_v2/sandbox.py",
                 "toolchain/bin/rustc", "toolchain/bin/cargo"]
        code = "import hashlib,json,pathlib,sys;print(json.dumps({p:hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest() for p in sys.argv[1:]}))"
        i, o, e = self.run(["python3", "-c", code, *paths])
        i.channel.shutdown_write()
        result = o.read()
        if o.channel.recv_exit_status():
            raise RuntimeError("REMOTE_IDENTITY_FAILED")
        return json.loads(result)


class Slot:
    def __init__(self, remote, task, arm):
        self.i, self.o, self.e = remote.run(["python3", "-u", "pilot_service.py", "--root", remote.root, "--arm", arm])
        self.ready = self.send(task)

    def send(self, value):
        self.i.write(json.dumps(value) + "\n")
        self.i.flush()
        line = self.o.readline()
        if not line:
            raise RuntimeError("REMOTE_SERVICE_CLOSED")
        return json.loads(line)

    def close(self):
        self.i.channel.shutdown_write()
        if self.o.channel.recv_exit_status():
            raise RuntimeError("REMOTE_SERVICE_FAILED")


INSTRUCTIONS = (
    "You are editing one ALVA function with the advertised tools. Read it, then "
    "submit the replacement body using the format shown by read_target. "
    "Keep the declaration unchanged. Prepare, fix any rejection, then publish a passing proposal."
)
TOOLS = [
    {"type": "function", "function": {"name": "read_target",
        "description": "Read the current function declaration and editable body.",
        "parameters": {"type": "object", "properties": {"function": {"type": "string"}},
                       "required": ["function"], "additionalProperties": False}}},
    {"type": "function", "function": {"name": "prepare_change",
        "description": "Stage and test a replacement function body using the current view ID.",
        "parameters": {"type": "object", "properties": {"view_id": {"type": "string"}, "body": {"type": "string"}},
                       "required": ["view_id", "body"], "additionalProperties": False}}},
    {"type": "function", "function": {"name": "publish_change",
        "description": "Publish a successfully prepared proposal.",
        "parameters": {"type": "object", "properties": {"proposal_id": {"type": "string"}},
                       "required": ["proposal_id"], "additionalProperties": False}}},
]


def power():
    rng = random.Random(8066)
    rates = []
    for base in (0.5, 0.7, 0.8, 0.9):
        for gain in (0.10, 0.20):
            passes = 0
            new = min(base + gain, 1)
            for _ in range(5000):
                pairs = [(rng.random() < base, rng.random() < new) for _ in range(24)]
                wins = sum(b and not a for a, b in pairs)
                losses = sum(a and not b for a, b in pairs)
                passes += wins > losses
            rates.append({"baseline_assumption": base, "candidate_assumption": new,
                          "probability_observed_candidate_higher": passes / 5000})
    return rates


def registration(remote):
    rng = random.Random(2601115)
    arms = list(itertools.permutations(("sexpr", "old", "new")))
    groups = [(i, r) for i in range(len(TASKS)) for r in (1, 2)]
    rng.shuffle(groups)
    return {"status": "FROZEN_NONINDEPENDENT_PILOT", "model": "deepseek-flash",
            "parameters": {"thinking": {"type": "enabled"}, "reasoning_effort": "low",
                           "max_tokens": 8192, "stream": False},
            "limits": {"seconds": 480, "callbacks": 24, "tokens_between_requests": 600000},
            "instructions": INSTRUCTIONS, "tools": TOOLS, "identities": remote.identity(),
            "local": {name: sha((HERE / name).read_bytes()) for name in
                      ("pilot_runner.py", "pilot_service.py", "pilot_tasks.py")},
            "provider_adapter": {name: sha((CORE / "benchmarks/compact_deepseek" / name).read_bytes())
                                 for name in ("api.py", "runner.py")},
            "schedule": [{"task": i, "replicate": r, "arm": arm} for g, (i, r) in enumerate(groups)
                         for arm in arms[g % len(arms)]],
            "power_sensitivity": power(),
            "design_limits": [
                "Tasks authored during this implementation, with narrow arithmetic/string requirements.",
                "Old arm uses the historical AEP projection and parser binary; all arms use the same Host, guard and Linux behavior evaluator.",
                "AEP old arm has old syntax acceptance. First pass comparison includes the matching editable syntax surface.",
                "No slot replacement or provider retry. Infrastructure failure holds the remaining schedule.",
                "Report observed first parse/check pass, passing tests, publication and usage by arm. No default promotion from this non-independent pilot.",
            ]}


def conversation(api, slot, task, frozen, row, trace):
    initial = {"function": "m." + task[0], "requirement": task[5]}
    messages = [{"role": "system", "content": frozen["instructions"]},
                {"role": "user", "content": json.dumps(initial)}]
    trace["messages"] = messages
    trace["responses"] = []
    reports = []
    row.update(first_prepare=None, first_parse_check_pass=False, published=False, callbacks=0)
    start = time.monotonic()
    limits = frozen["limits"]
    try:
        while row["callbacks"] < limits["callbacks"]:
            remaining = limits["seconds"] - (time.monotonic() - start)
            if remaining <= 0 or (totals(reports)["totalTokens"] or 0) >= limits["tokens_between_requests"]:
                row["stop"] = "OBSERVATION_LIMIT"
                return
            payload = dict(model=frozen["model"], messages=messages, tools=frozen["tools"], **frozen["parameters"])
            result = bounded_request(api, payload, remaining)
            trace["responses"].append(result)
            if result.get("model") != frozen["model"]:
                raise ProviderFault("REPORTED_MODEL_MISMATCH")
            report = usage(result.get("usage") or {})
            reports.append(report)
            if type(report["totalTokens"]) is not int:
                raise ProviderFault("MISSING_REPORTED_TOTAL")
            choice = result["choices"][0]
            message = choice["message"]
            calls = message.get("tool_calls") or []
            if choice.get("finish_reason") == "insufficient_system_resource":
                raise ProviderFault("PROVIDER_INSUFFICIENT_SYSTEM_RESOURCE")
            if not calls:
                row["stop"] = choice.get("finish_reason", "NO_TOOL_CALL")
                return
            messages.append(message)
            for call in calls:
                if row["callbacks"] >= limits["callbacks"]:
                    row["stop"] = "CALLBACK_LIMIT"
                    return
                name = call["function"]["name"]
                try:
                    args = json.loads(call["function"]["arguments"])
                    value = model_result(slot.send({"action": "tool", "name": name, "arguments": args}))
                except (TypeError, ValueError):
                    value = {"isError": True, "structuredContent": {"status": "REJECTED", "reason": "INVALID_TOOL_ARGUMENTS"}}
                row["callbacks"] += 1
                response = value["structuredContent"]
                status = response["status"]
                if status in ("BLOCKED", "PUBLISHED_UNVERIFIED"):
                    raise RuntimeError("HOST_HOLD_" + status)
                if name == "prepare_change" and row["first_prepare"] is None:
                    row["first_prepare"] = status
                    reason = response.get("reason", "")
                    row["first_parse_check_pass"] = status in ("PREPARED", "VALIDATION_FAILED", "UNCHANGED", "SCOPE_UNVERIFIED", "SCOPE_VIOLATION")
                    row["first_diagnostic"] = ("compact_parse" if "E_AEP_COMPACT_PARSE" in reason else
                                               "sexpr_parse" if "E_AEP_BODY_PARSE" in reason else
                                               "semantic_check" if "E_AEP_BODY_CHECK" in reason else None)
                messages.append({"role": "tool", "tool_call_id": call["id"], "content": json.dumps(value, ensure_ascii=False)})
                if name == "publish_change" and status == "PUBLISHED":
                    row["published"] = response.get("fresh_authority_matches") is True
                    row["stop"] = "PUBLISHED"
                    return
        row["stop"] = "CALLBACK_LIMIT"
    finally:
        row["usage"] = totals(reports)
        row["seconds"] = round(time.monotonic() - start, 3)


def main():
    parser = argparse.ArgumentParser()
    for name in ("host", "user", "root"):
        parser.add_argument("--" + name, required=True)
    for name in ("credentials", "registration", "output"):
        parser.add_argument("--" + name, required=True, type=Path)
    parser.add_argument("--register-only", action="store_true")
    args = parser.parse_args()
    remote = Remote(args.host, args.user, args.root)
    try:
        if args.register_only:
            if args.registration.exists():
                raise RuntimeError("REGISTRATION_ALREADY_EXISTS")
            save(args.registration, registration(remote))
            return
        frozen = json.loads(args.registration.read_bytes())
        if registration(remote) != frozen:
            raise RuntimeError("REGISTRATION_DRIFT")
        args.output.mkdir(parents=True, exist_ok=False)
        api = API(args.credentials)
        rows = []
        for entry in frozen["schedule"]:
            task = TASKS[entry["task"]]
            row = dict(entry, name=task[0])
            trace = {}
            slot = None
            try:
                if remote.identity() != frozen["identities"]:
                    raise RuntimeError("REMOTE_IDENTITY_DRIFT")
                slot = Slot(remote, task, entry["arm"])
                conversation(api, slot, task, frozen, row, trace)
                assert slot.send({"action": "finish"})["source_unchanged"]
            except Exception as error:
                row["hold"] = type(error).__name__ + ":" + str(error)[:150]
            finally:
                if slot:
                    try:
                        slot.close()
                    except Exception:
                        row["hold"] = "REMOTE_CLEANUP_NOT_CONFIRMED"
            rows.append(row)
            save(args.output / ("%03d-private.json" % len(rows)), trace)
            save(args.output / "summary.json", {"rows": rows, "requests": api.submitted_chat_requests})
            print(json.dumps(row), flush=True)
            if "hold" in row:
                break
    finally:
        remote.client.close()


if __name__ == "__main__":
    main()
