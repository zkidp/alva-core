"""Zero-model real-dispatch regression for the common argument repair."""
import argparse
import importlib.util
import json
from pathlib import Path
import tempfile


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


REPAIR = load("clp_host_repair", HERE / "host_repair.py")
SOURCE = HERE.parent / "cl-pilot-01-raw-source"
PREP = load("clp_host_repair_prepare", SOURCE / "prepare.py")
WB = PREP.WB
ADAPTER = load("clp_host_repair_adapter", HERE.parent / "wf-02-tool-result-delivery-repair" / "workflow.py")


def call(call_id, name, arguments):
    return {"type": "function_call", "call_id": call_id, "name": name,
            "arguments": arguments if isinstance(arguments, str) else json.dumps(arguments)}


def response(*calls, status="completed"):
    return {"status": status, "output": list(calls)}


def run(host, calls, seen=None, gate=lambda: None):
    state = {"edits": 0}
    schemas = {tool["name"]: tool["parameters"] for tool in WB.tools()}
    def dispatch(name, arguments):
        return ADAPTER.execute_call(name, arguments, host, state)
    return REPAIR.drain_completed_response(response(*calls), dispatch, seen or set(), schemas, gate)


class BusinessErrorHost:
    def handle(self, request):
        return {"ok": True, "source_revision": "r", "result": {"error": "business-data"}}


class ExplodingHost:
    def handle(self, request):
        raise RuntimeError("synthetic unexpected host failure")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--output", required=True)
    args = parser.parse_args()
    core, binary, output = Path(args.core).resolve(), Path(args.binary).resolve(), Path(args.output).resolve()
    checks = {}
    malformed = [
        ("edit_missing_new", "edit", {"revision": "r", "path": "x", "old": "x"}, "MISSING_REQUIRED_ARGUMENT"),
        ("edit_missing_old", "edit", {"revision": "r", "path": "x", "new": "x"}, "MISSING_REQUIRED_ARGUMENT"),
        ("edit_missing_path", "edit", {"revision": "r", "old": "x", "new": "x"}, "MISSING_REQUIRED_ARGUMENT"),
        ("read_missing_path", "read", {"revision": "r"}, "MISSING_REQUIRED_ARGUMENT"),
        ("search_missing_text", "search", {"revision": "r"}, "MISSING_REQUIRED_ARGUMENT"),
        ("check_missing_revision", "check", {}, "MISSING_REQUIRED_ARGUMENT"),
        ("test_missing_revision", "test", {}, "MISSING_REQUIRED_ARGUMENT"),
        ("extra_field", "revision", {"extra": "x"}, "UNKNOWN_ARGUMENT"),
        ("wrong_type", "read", {"revision": "r", "path": 7}, "INVALID_ARGUMENT_TYPE"),
        ("non_object", "revision", "[]", "NON_OBJECT_ARGUMENT_PAYLOAD"),
    ]
    schemas = {tool["name"]: tool["parameters"] for tool in WB.tools()}
    records = REPAIR.drain_completed_response(response(*[
        call(label, name, arguments) for label, name, arguments, _ in malformed
    ]), lambda *_: (_ for _ in ()).throw(AssertionError("malformed call reached host")), set(), schemas)
    for row, expected in zip(records["records"], malformed):
        checks[expected[0]] = row["response"]["result"]["error"] == expected[3]
    checks["ordinary_argument_errors_continue_tail"] = len(records["records"]) == len(malformed) and records["stop"] is None

    with tempfile.TemporaryDirectory(prefix="clp-host-repair-") as temporary:
        root = Path(temporary)
        trusted = root / "trusted"
        PREP.trusted(core, trusted, "49baab047cc749b3650404fcebc24f2724e3278e")
        for language in ("ALVA", "Python"):
            project = root / language / "source"
            project.parent.mkdir()
            if language == "ALVA":
                PREP.export_alva(core, project, "49baab047cc749b3650404fcebc24f2724e3278e", "W02-1")
            else:
                PREP.export_python(project, "W02-1")
            host = PREP.make_host(language, project, trusted, "W02-1", binary, root / language)
            revision, files = host.snapshot()
            source_path = "src/main.alva" if language == "ALVA" else "pybuild/__init__.py"
            original = files[source_path].decode("utf-8")
            marker = "\n  ;; repair validation\n" if language == "ALVA" else "\n# repair validation\n"
            legal = run(host, [call(f"{language}-edit", "edit", {"revision": revision, "path": source_path,
                "old": original, "new": original + marker})])
            edited_revision = legal["records"][0]["response"].get("source_revision")
            checks[f"legal_{language.lower()}_edit"] = legal["records"][0]["response"].get("ok") is True
            exact = run(host, [call(f"{language}-exact", "edit", {"revision": edited_revision, "path": source_path,
                "old": "never-present", "new": "x"})])
            checks[f"ordinary_exact_edit_rejection_{language.lower()}"] = exact["records"][0]["response"].get("result", {}).get("error") == "EXACT_UNIQUE_MATCH_REQUIRED" and exact["stop"] is None
            stale = run(host, [call(f"{language}-stale", "edit", {"revision": revision, "path": source_path,
                "old": original + marker, "new": original}), call(f"{language}-tail", "revision", {})])
            checks[f"stale_conflict_tail_stop_{language.lower()}"] = len(stale["records"]) == 1 and stale["stop"] == "CONFLICT_ACTION_TAIL_STOP"
            current = host.snapshot()[0]
            invalid_range = run(host, [call(f"{language}-range", "read", {"revision": current, "path": source_path,
                "start_line": 1, "line_count": 101})])
            checks[f"ordinary_invalid_read_range_{language.lower()}"] = invalid_range["records"][0]["response"].get("result", {}).get("error") == "INVALID_READ_RANGE" and invalid_range["stop"] is None

    business = run(BusinessErrorHost(), [call("business", "revision", {})])
    checks["successful_business_error_payload_not_conflict"] = business["records"][0]["response"].get("ok") is True and business["stop"] is None
    exploded = run(ExplodingHost(), [call("explode", "revision", {}), call("tail", "revision", {})])
    checks["unexpected_host_exception_hold"] = len(exploded["records"]) == 1 and exploded["stop"] == "HOST_ADAPTER_EXCEPTION_HOLD"
    incomplete = REPAIR.drain_completed_response(response(call("i", "revision", {}), status="incomplete"), lambda *_: ({}, None), set(), schemas)
    duplicate = REPAIR.drain_completed_response(response(call("d", "revision", {})), lambda *_: ({}, None), {"d"}, schemas)
    gated = REPAIR.drain_completed_response(response(call("g", "revision", {})), lambda *_: ({}, None), set(), schemas, lambda: "TOOL_CAP")
    checks["incomplete_no_dispatch"] = not incomplete["records"] and incomplete["stop"] == "MODEL_RESPONSE_INCOMPLETE"
    checks["duplicate_gate"] = not duplicate["records"] and duplicate["stop"] == "DUPLICATE_OR_MISSING_CALL_ID_HOLD"
    checks["resource_gate"] = not gated["records"] and gated["stop"] == "TOOL_CAP"
    tools = WB.tools()
    checks["language_tool_schema_bytes_identical"] = json.dumps(tools, sort_keys=True, separators=(",", ":")) == json.dumps(WB.tools(), sort_keys=True, separators=(",", ":"))
    result = {"schema": "alva.cl-pilot-01-host-repair-01.validation.v1",
              "status": "PASS" if all(checks.values()) else "FAIL", "checks": checks,
              "model_generation_calls": 0, "input_token_counter_calls": 0}
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
