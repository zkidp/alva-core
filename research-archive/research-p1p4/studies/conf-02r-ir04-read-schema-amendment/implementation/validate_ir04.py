"""IR04 additive, zero-model qualification for the strict read encoding amendment."""
from __future__ import annotations

import copy
import hashlib
import importlib.util
import json
import tempfile
from pathlib import Path

from contract_engine import canonical, materialize, sha
from provider_contract import TOOLS, build, counter_body
from tool_dispatcher import Dispatcher, MAX_RESULT_BYTES

HERE = Path(__file__).resolve().parent
def load_old_provider(old_implementation: Path):
    spec = importlib.util.spec_from_file_location("ir04_old_provider_contract", old_implementation / "provider_contract.py")
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(package_path: Path, binary: Path, old_implementation: Path, output: Path) -> dict:
    package = json.loads(package_path.read_text(encoding="utf-8"))
    old_provider = load_old_provider(old_implementation)
    checks: dict[str, bool] = {}

    read_tool = next(tool for tool in TOOLS if tool["name"] == "read")
    read_schema = read_tool["parameters"]
    checks["strict_read_all_properties_required"] = (
        read_tool["strict"] is True
        and set(read_schema["required"]) == set(read_schema["properties"])
        and read_schema["additionalProperties"] is False
    )
    checks["strict_read_nullable_defaults"] = (
        read_schema["properties"]["start_line"] == {"type": ["integer", "null"], "minimum": 1}
        and read_schema["properties"]["line_count"] == {"type": ["integer", "null"], "minimum": 1, "maximum": 100}
    )
    old_tools = copy.deepcopy(old_provider.TOOLS)
    old_read = next(tool for tool in old_tools if tool["name"] == "read")
    old_read["parameters"]["properties"]["start_line"] = {"type": ["integer", "null"], "minimum": 1}
    old_read["parameters"]["properties"]["line_count"] = {"type": ["integer", "null"], "minimum": 1, "maximum": 100}
    old_read["parameters"]["required"] = ["revision", "path", "start_line", "line_count"]
    checks["only_read_schema_changed"] = old_tools == TOOLS

    old_request = old_provider.build(package)
    new_request = build(package)
    for key in old_request:
        if key != "tools":
            checks[f"request_field_{key}_unchanged"] = old_request[key] == new_request[key]
    checks["counter_request_exact_projection"] = counter_body(new_request) == {
        key: new_request[key]
        for key in ("model", "reasoning", "instructions", "input", "tools", "tool_choice", "parallel_tool_calls", "truncation")
    }

    with tempfile.TemporaryDirectory(prefix="conf-ir04-") as tmp:
        root = Path(tmp)
        materialize(package["initial_source_tree"], root)
        dispatcher = Dispatcher(root, binary, package["public_behavioral_verifier"])
        revision = dispatcher.revision()
        default_result = dispatcher.call(
            "read",
            {"revision": revision, "path": "src/logic.alva", "start_line": None, "line_count": None},
            "default",
        )
        source_lines = (root / "src/logic.alva").read_text(encoding="utf-8").splitlines()
        expected_default = {
            "ok": True,
            "path": "src/logic.alva",
            "start_line": 1,
            "lines": source_lines[:100],
            "eof": len(source_lines) <= 100,
            "next_start_line": None if len(source_lines) <= 100 else 101,
            "revision": revision,
        }
        checks["old_omitted_equals_amended_null_defaults"] = default_result == expected_default
        explicit_result = dispatcher.call(
            "read",
            {"revision": revision, "path": "src/logic.alva", "start_line": 2, "line_count": 1},
            "explicit",
        )
        checks["explicit_paging_unchanged"] = (
            explicit_result.get("start_line") == 2
            and explicit_result.get("lines") == source_lines[1:2]
            and explicit_result.get("next_start_line") == (None if len(source_lines) <= 2 else 3)
        )
        stale = dispatcher.call(
            "read",
            {"revision": "STALE", "path": "src/logic.alva", "start_line": None, "line_count": None},
            "stale",
        )
        checks["stale_revision_rejected"] = stale.get("error") == "STALE_REVISION"
        hidden = dispatcher.call(
            "read",
            {"revision": revision, "path": "hidden.json", "start_line": None, "line_count": None},
            "hidden",
        )
        checks["path_visibility_unchanged"] = hidden.get("message") == "PATH_NOT_VISIBLE"
        null_default_bytes = len(json.dumps(default_result, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode())
        checks["read_result_bounded"] = null_default_bytes <= MAX_RESULT_BYTES
        missing = dispatcher.call("read", {"revision": revision, "path": "src/logic.alva"}, "missing")
        checks["strict_runtime_missing_nullable_fields_fail_closed"] = missing.get("message") == "ARGUMENT_SCHEMA"

    files = {path.name: digest(path) for path in sorted(HERE.glob("*.py"))}
    status = "PASS" if all(checks.values()) else "FAIL"
    result = {
        "schema": "alva.conf-02r-ir04.logical-equivalence-validation.v1",
        "status": status,
        "checks": checks,
        "implementation_sha256": files,
        "model_generation_requests": 0,
        "calibration_slots": 0,
    }
    output.write_bytes(canonical(result) + b"\n")
    return result


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument("--package", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--old-implementation", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = run(args.package, args.binary, args.old_implementation, args.output)
    print(json.dumps({"status": result["status"], "checks": len(result["checks"])}))
    raise SystemExit(0 if result["status"] == "PASS" else 2)
