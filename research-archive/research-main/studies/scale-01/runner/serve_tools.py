"""Isolated JSONL tool service; credentials and model transports are absent."""
import argparse
import json
from pathlib import Path
import sys
import tempfile

from integrations.benchmark_runtime_v2.sandbox import SDK
from integrations.codex.maintenance_host import AgentProcess, project_source_loader
from replay_s1 import RecordedEvaluator, project_files
from shared_pipeline import CompilerDrafts, SharedHost
from local_tool_service import InfrastructureFault, ToolService


def serve(service, incoming, outgoing, receipts):
    """Caller owns the isolated project and records one private receipt per call."""
    for line in incoming:
        if len(line.encode()) > 1024 * 1024:
            raise InfrastructureFault("REQUEST_SIZE_LIMIT")
        request = json.loads(line)
        method = request.get("method")
        if method == "tools/list":
            value = {"tools": service.tools}
        elif method == "tools/call":
            params = request["params"]
            result = service.call(params["name"], params["arguments"])
            # Only the plain text reply enters model context. Trusted result,
            # handle maps and complete receipts never cross this boundary.
            value = {"content": result["content"], "status": result["status"]}
            receipts.write(json.dumps(service.receipt()) + "\n")
            receipts.flush()
        elif method == "close":
            break
        else:
            value = {"status": "REJECTED", "reason": "METHOD_NOT_EXPOSED"}
        outgoing.write(json.dumps({"id": request.get("id"), "result": value}) + "\n")
        outgoing.flush()


def main():
    from tokenizers import Tokenizer
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("project", "alva", "toolchain", "registry", "tokenizer", "policy", "receipts"):
        parser.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    parser.add_argument("--assertions", type=Path)
    parser.add_argument("--arm", choices=("T0", "T1", "N"), required=True)
    args = parser.parse_args()
    tokenizer = Tokenizer.from_file(str(args.tokenizer))
    files = project_files(args.project)
    policy = json.loads(args.policy.read_text(encoding="utf-8"))
    assertions = args.assertions.read_text(encoding="utf-8") if args.assertions else ""
    sdk = SDK(args.alva, args.toolchain, args.registry)
    with tempfile.TemporaryDirectory(prefix="scale01-service-") as temporary, args.receipts.open("x", encoding="utf-8") as receipts:
        project = Path(temporary)
        for name, data in files.items():
            target = project / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        evaluator = RecordedEvaluator(sdk, "scale01", assertions=assertions)
        host = SharedHost(lambda: AgentProcess(args.alva), project / "alva.toml", policy,
                          project_source_loader(project / "alva.toml"), evaluator, projection="compact_multiline")
        service = ToolService(args.arm, host, CompilerDrafts(args.alva), lambda text: tokenizer.encode(text, add_special_tokens=False).ids)
        try:
            serve(service, sys.stdin, sys.stdout, receipts)
        finally:
            service.close()


if __name__ == "__main__":
    main()
