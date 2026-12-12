"""Check, build and run every corpus test in the formal namespace executor."""
import argparse
import json
from pathlib import Path
import re

from integrations.benchmark_runtime_v2.sandbox import SDK
from integrations.codex.maintenance_evaluator import LinuxProjectEvaluator
from integrations.codex.maintenance_host import AgentProcess
from replay_s1 import project_files


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("corpus", "alva", "toolchain", "registry", "receipts"):
        parser.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    args = parser.parse_args()
    evaluator = LinuxProjectEvaluator(SDK(args.alva, args.toolchain, args.registry), "scale01")
    with args.receipts.open("x", encoding="utf-8") as receipts:
        for size in ("S1", "S2", "S3", "S4"):
            project = args.corpus / size
            native = AgentProcess(args.alva)
            try:
                result = native.request("tools/call", {"name": "begin_transaction",
                    "arguments": {"project": str(project / "alva.toml")}})
                if result["isError"]:
                    raise RuntimeError("Corpus import failed")
                revision = result["structuredContent"]["project_revision"]
            finally:
                native.close()
            receipt = evaluator(project_files(project), revision)
            test_count = re.findall(r"test result: ok\. (\d+) passed", receipt.get("test", {}).get("stdout", ""))
            row = {"size": size, "passed": receipt["status"] == "PASS",
                   "tests_passed": list(map(int, test_count)), "receipt": receipt}
            receipts.write(json.dumps(row) + "\n")
            receipts.flush()
            print(json.dumps({key: value for key, value in row.items() if key != "receipt"}), flush=True)
            if not row["passed"]:
                raise RuntimeError("Corpus failed, inspect before continuing")
