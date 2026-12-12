"""Trusted local Linux JSON-lines launcher; no model/provider/SSH/credential code.

Config stays operator-owned outside the candidate tree. Only the seven-plus
advertised coding tools are reachable through stdin. This is not a new sandbox:
candidate compilation/execution delegates to the existing LinuxProjectEvaluator.
"""
import argparse
import hashlib
import json
from pathlib import Path
import shutil
import sys
import tempfile
import tomllib


def run(config_path, core):
    if sys.platform != "linux":
        raise RuntimeError("UNSUPPORTED_PLATFORM_NO_HOST_EXECUTION_FALLBACK")
    sys.path.insert(0, str(core.resolve()))
    from integrations.benchmark_runtime_v2.sandbox import SDK
    from integrations.codex.maintenance_evaluator import LinuxProjectEvaluator
    from integrations.codex.maintenance_host import AgentProcess, project_source_loader
    from shared_pipeline import CompilerDrafts, SharedHost
    from tool_service import ToolService, AdapterHold

    cfg = json.loads(config_path.read_bytes())
    evidence = Path(cfg['evidence']).resolve()
    evidence.mkdir(parents=True, exist_ok=False)
    binary = Path(cfg["binary"]).resolve()
    if hashlib.sha256(binary.read_bytes()).hexdigest() != cfg["binary_sha256"]:
        raise RuntimeError("BINARY_IDENTITY_MISMATCH")
    source = Path(cfg["project"]).resolve()
    files = project_source_loader(source)()
    manifest = tomllib.loads(files["alva.toml"].decode())
    sdk = SDK(binary, Path(cfg["toolchain"]).resolve(), Path(cfg["registry"]).resolve())
    with tempfile.TemporaryDirectory(prefix="scale01-service-") as tmp:
        root = Path(tmp)
        for name, data in files.items():
            path = root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(data)
        evaluator = LinuxProjectEvaluator(sdk, manifest["project"]["name"], assertions=cfg.get("assertions", ""))
        host = SharedHost(lambda: AgentProcess(binary), root / "alva.toml", cfg["policy"],
                          project_source_loader(root / "alva.toml"), evaluator,
                          projection="compact_multiline", lean_reads=True)
        service = ToolService(cfg["arm"], host, CompilerDrafts(binary), files)
        print(json.dumps({"ready": True, "tools": service.tools}), flush=True)
        try:
            while line := sys.stdin.readline(1024**2 + 1):
                if len(line.encode()) > 1024**2:
                    raise AdapterHold("REQUEST_BOUND_EXCEEDED")
                request = json.loads(line)
                if request == {"action": "close"}:
                    print(json.dumps({"closed": True}), flush=True)
                    break
                if not isinstance(request, dict) or set(request) != {"name", "arguments"}:
                    raise AdapterHold("INVALID_TRUSTED_TRANSPORT_ENVELOPE")
                reply = service.call(request["name"], request["arguments"])
                print(json.dumps({"content": reply, "terminal": service.finished,
                                  "conflict": service.last_conflict}, ensure_ascii=False), flush=True)
                if service.finished:
                    break
        finally:
            try:
                service.close()
            finally:
                for name, data in files.items():
                    saved = evidence / 'original-source' / name
                    saved.parent.mkdir(parents=True, exist_ok=True)
                    saved.write_bytes(data)
                if (root / 'alva-air').exists():
                    shutil.copytree(root / 'alva-air', evidence / 'authority')
                (evidence / 'host-summary.json').write_text(json.dumps({
                    'host_work': host.work, 'calls': service.calls, 'terminal': service.finished,
                    'hold': service.hold, 'source_unchanged': files == project_source_loader(source)(),
                }, indent=2) + '\n', encoding='utf-8')
        if files != project_source_loader(source)():
            raise RuntimeError("ORIGINAL_SOURCE_CHANGED")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", type=Path, required=True)
    parser.add_argument("--config", type=Path, required=True)
    args = parser.parse_args()
    run(args.config.resolve(), args.core)
