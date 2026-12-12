"""Read a public synthetic function after preparing an unpublished candidate."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile

from integrations.benchmark_runtime_v2.sandbox import SDK
from integrations.codex.maintenance_host import AgentProcess, project_source_loader
from replay_s1 import RecordedEvaluator, project_files
from shared_pipeline import CompilerDrafts, SharedHost
from tool_service import ToolService


BASELINE = 'module m version "1";\nexport f;\nfn f(x: i64) -> i64 pure { x + 1 }\n'
MANIFEST = '[project]\nname="h4probe"\n[modules]\nm="m.alva"\n'


def probe(binary, toolchain, registry):
    sdk = SDK(binary, toolchain, registry)
    compiler = CompilerDrafts(binary)
    rows = {}
    for arm in ("T0", "T1", "N"):
        with tempfile.TemporaryDirectory(prefix="alva-h4-probe-") as temporary:
            project = Path(temporary)
            manifest = project / "alva.toml"
            manifest.write_text(MANIFEST, encoding="utf-8")
            (project / "m.alva").write_text(BASELINE, encoding="utf-8")
            host = SharedHost(lambda: AgentProcess(binary), manifest, {"component_modules": ["m"]},
                              project_source_loader(manifest), RecordedEvaluator(sdk, "h4probe"),
                              projection="compact_multiline")
            service = ToolService(arm, host, compiler, project_files(project))
            try:
                view = json.loads(service.call("revision", {}))["view_id"]
                if arm == "N":
                    edit = {"edits": [{"kind": "body", "target": "m.f", "source": "{ x + 99 }"}]}
                    read = ("read_target", {"function": "m.f"})
                else:
                    edit = {"replacements": [{"path": "m.alva", "old": "x + 1", "new": "x + 99"}]}
                    read = ("read", {"path": "m.alva", "start": 3, "count": 1})
                prepared = json.loads(service.call("prepare_change", {"view_id": view, **edit}))
                if prepared["status"] != "PREPARED":
                    raise ValueError(f"Public probe preparation failed for {arm}")
                reply = service.call(*read)
                rows[arm] = {"prepared": True, "baseline_visible": "x + 1" in reply,
                             "candidate_visible": "x + 99" in reply}
            finally:
                service.close()
    return {"compiler_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
            "model_calls": 0, "arms": rows}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("alva", "toolchain", "registry"):
        p.add_argument(f"--{name}", type=lambda value: Path(value).resolve(), required=True)
    args = p.parse_args()
    print(json.dumps(probe(args.alva, args.toolchain, args.registry), indent=2))
