"""Public-corpus, real Host failure probes. No task package and no model transport."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import time
import tomllib

from integrations.benchmark_runtime_v2.sandbox import SDK
from integrations.codex.maintenance_host import AgentProcess, project_source_loader, snapshot_digest
from replay_s1 import RecordedEvaluator, project_files
from shared_pipeline import CompilerDrafts, SharedHost
from local_tool_service import ToolService


def disk_snapshot(project):
    return snapshot_digest({path.relative_to(project).as_posix(): path.read_bytes()
                            for path in project.rglob("*") if path.is_file()})


def run(args):
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(args.tokenizer))
    compiler = CompilerDrafts(args.alva)
    sdk = SDK(args.alva, args.toolchain, args.registry)
    baseline = project_files(args.project)
    _, declarations = compiler.describe(baseline)
    modules = tomllib.loads(baseline["alva.toml"].decode())["modules"]
    allowed = sorted(module for module in modules if module != "scale.entry")
    if not allowed or "scale.entry" not in modules:
        raise ValueError("Expected the public S1 core and entry")
    module = allowed[0]
    path = modules[module]
    # The added helper is public probe code, independent of any study task.
    good = "\nfn wp3_probe_helper() -> i64 { 1 }\n"
    invalid_semantic = "\nfn wp3_probe_helper() -> i64 { wp3_probe_missing() }\n"
    cases = ("malformed_compact", "semantic_invalid", "behavioral_failure", "out_of_scope", "expired_view", "source_changed")
    rows = []
    with tempfile.TemporaryDirectory(prefix="scale01-fault-") as temporary:
        for case in cases:
            feedback = []
            for arm in ("T0", "T1", "N"):
                project = Path(temporary) / case / arm
                for name, data in baseline.items():
                    destination = project / name
                    destination.parent.mkdir(parents=True, exist_ok=True)
                    destination.write_bytes(data)
                advance = [0]
                assertions = ("\n#[cfg(test)] mod wp3_public_failure { #[test] fn intentional_failure() { assert!(false, \"public fault probe\"); } }\n"
                              if case == "behavioral_failure" else "")
                evaluator = RecordedEvaluator(sdk, "scale01", assertions=assertions)
                host = SharedHost(lambda: AgentProcess(args.alva), project / "alva.toml",
                                  {"component_modules": allowed, "allow_component_externs": True},
                                  project_source_loader(project / "alva.toml"), evaluator,
                                  projection="compact_multiline", clock=lambda: time.monotonic() + advance[0])
                service = ToolService(arm, host, compiler, lambda text: tokenizer.encode(text, add_special_tokens=False).ids)
                try:
                    view = service.call("open_project", {})["feedback"]["view_id"]
                    selected_module, selected_path = module, path
                    source = good
                    if case == "malformed_compact":
                        source = "\nfn wp3_probe_helper() -> i64 { @ }\n"
                    elif case == "semantic_invalid":
                        source = invalid_semantic
                    elif case == "out_of_scope":
                        selected_module, selected_path = "scale.entry", modules["scale.entry"]
                    elif case == "expired_view":
                        advance[0] = 901
                    elif case == "source_changed":
                        (project / path).write_bytes(baseline[path] + b"\n")
                    before = disk_snapshot(project)
                    replacement = {"path": selected_path, "old": baseline[selected_path].decode(),
                                   "new": baseline[selected_path].decode() + source}
                    edit = {"kind": "add_function", "target": selected_module + ".wp3_probe_helper", "source": source}
                    response = service.call("prepare_change", {"view_id": view,
                        **({"edits": [edit]} if arm == "N" else {"replacements": [replacement]})})
                    attempted_publish = service.call("publish_change", {"proposal_id": "p999"})
                    after = disk_snapshot(project)
                    row = {"case": case, "arm": arm, "status": response["status"],
                           "feedback": response["feedback"], "model_content": response["content"],
                           "no_partial_publish": before == after,
                           "publish_rejected": attempted_publish["status"] == "REJECTED",
                           "evaluation_runs": host.work["evaluation_runs"]}
                    row["passed"] = row["status"] == "REJECTED" and row["no_partial_publish"] and row["publish_rejected"]
                    rows.append(row)
                    feedback.append(response["content"])
                finally:
                    service.close()
            identical = len(set(feedback)) == 1
            for row in rows[-3:]:
                row["identical_model_feedback"] = identical
                row["passed"] = row["passed"] and identical
    return {"zero_model_calls": True, "private_tasks_read": False,
            "compiler_sha256": hashlib.sha256(args.alva.read_bytes()).hexdigest(),
            "cases": rows, "passed": all(row["passed"] for row in rows)}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("project", "alva", "toolchain", "registry", "tokenizer", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    args = parser.parse_args()
    result = run(args)
    with args.output.open("x", encoding="utf-8") as output:
        json.dump(result, output, indent=2)
        output.write("\n")
    raise SystemExit(not result["passed"])
