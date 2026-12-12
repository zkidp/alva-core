"""Run a zero-provider synthetic action flow through the real Workbench."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import tempfile

import workflow


APPLICATION = "49baab047cc749b3650404fcebc24f2724e3278e"
COMMON = Path(__file__).resolve().parents[1] / "wf-02-common-workflow-repair"


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    parser.add_argument("--binary", required=True)
    args = parser.parse_args()
    core, binary = Path(args.core).resolve(), Path(args.binary).resolve()

    runner_spec = importlib.util.spec_from_file_location("wf02_common_runner", COMMON / "run_single_development.py")
    runner = importlib.util.module_from_spec(runner_spec)
    runner_spec.loader.exec_module(runner)
    workbench_spec = importlib.util.spec_from_file_location("source_workbench", core / "scripts/source_workbench.py")
    workbench = importlib.util.module_from_spec(workbench_spec)
    workbench_spec.loader.exec_module(workbench)

    with tempfile.TemporaryDirectory(prefix="wf02-synthetic-flow-") as temporary:
        root = Path(temporary)
        source, output = root / "source", root / "build"
        source.mkdir()
        runner.export_source(core, source, APPLICATION)
        host = workbench.Workbench(source, binary, "T", output)
        state, seen, records = {"impact": None, "impact_after_edits": None, "edits": 0}, set(), []

        def action(name, arguments):
            ordinal = len(records) + 1
            response = {"status": "completed", "output": [{
                "type": "function_call", "name": name, "arguments": json.dumps(arguments),
                "call_id": f"synthetic-{ordinal}", "status": "completed"}]}
            drained = workflow.drain_completed_response(
                response, lambda tool, values: workflow.execute_call(tool, values, host, state), seen)
            assert len(drained["records"]) == 1 and drained["stop"] is None
            delivered = drained["records"][0]["response"]
            records.append({"ordinal": ordinal, "tool": name, "ok": delivered.get("ok"),
                            "result_type": type(delivered.get("result")).__name__,
                            "delivered_sha256": digest(delivered)})
            assert delivered.get("ok") is True
            return delivered

        initial = action("revision", {})["source_revision"]
        search = action("search", {"revision": initial, "text": "run_build"})
        assert isinstance(search["result"], list) and search["result"]
        read = action("read", {"revision": initial, "path": "src/main.alva", "start_line": 1, "line_count": 20})
        assert isinstance(read["result"], dict) and read["result"]["actual_range"]["line_count"] == 20
        original = "  (export main)\n\n  (fn main"
        changed = "  (export main)\n \n  (fn main"
        edited = action("edit", {"revision": initial, "path": "src/main.alva", "old": original, "new": changed})
        changed_revision = edited["source_revision"]
        assert changed_revision != initial
        reverted = action("edit", {"revision": changed_revision, "path": "src/main.alva",
                                    "old": changed, "new": original})
        final_revision = reverted["source_revision"]
        assert final_revision == initial
        check = action("check", {"revision": final_revision})
        build = action("build", {"revision": final_revision})
        actual = {"revision_restored": final_revision == initial,
                  "search_nonempty_list": isinstance(search["result"], list) and bool(search["result"]),
                  "read_dictionary": isinstance(read["result"], dict),
                  "check_returncode": check["result"]["returncode"],
                  "build_returncode": build["result"]["returncode"]}
        expected = {"revision_restored": True, "search_nonempty_list": True, "read_dictionary": True,
                    "check_returncode": 0, "build_returncode": 0}
        result = {"schema": "wf-02-tool-result-delivery-synthetic-flow-v1",
                  "status": "PASS" if actual == expected else "FAIL",
                  "application_commit": APPLICATION,
                  "core_commit": runner.git(core, "rev-parse", "HEAD"),
                  "binary_sha256": runner.sha(binary), "sequence": records,
                  "expected": expected, "actual": actual,
                  "generation_requests": 0, "input_token_counter_calls": 0}
        print(json.dumps(result, indent=2))
        if result["status"] != "PASS":
            raise SystemExit(1)


if __name__ == "__main__":
    main()
