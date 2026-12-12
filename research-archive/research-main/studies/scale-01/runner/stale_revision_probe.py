"""Inject an external AIR publication with unchanged sources, then reject a stale proposal."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import tomllib

from integrations.benchmark_runtime_v2.sandbox import SDK
from integrations.codex.maintenance_host import AgentProcess, project_source_loader, snapshot_digest
from fault_probe import disk_snapshot
from replay_s1 import RecordedEvaluator, project_files
from shared_pipeline import CompilerDrafts, SharedHost
from local_tool_service import InfrastructureFault, ToolService


def native_call(native, name, **arguments):
    response = native.request("tools/call", {"name": name, "arguments": arguments})
    if response.get("isError"):
        raise RuntimeError("Trusted external-writer injection failed: " + name)
    return response["structuredContent"]


def current_head(binary, project):
    native = AgentProcess(binary)
    try:
        opened = native_call(native, "begin_transaction", project=str(project / "alva.toml"))
        native_call(native, "abort_transaction", transaction_id=opened["transaction_id"])
        return opened["project_revision"]
    finally:
        native.close()


def run(args):
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(args.tokenizer))
    compiler = CompilerDrafts(args.alva)
    sdk = SDK(args.alva, args.toolchain, args.registry)
    baseline = project_files(args.project)
    modules = tomllib.loads(baseline["alva.toml"].decode())["modules"]
    allowed = sorted(module for module in modules if module != "scale.entry")
    module = allowed[0]
    path = modules[module]
    helper = "wp3stalecandidate98217"
    external_helper = "wp3externalwriter98217"
    candidate_source = "\nfn " + helper + "() -> i64 { 1 }\n"
    external_source = "\nfn " + external_helper + "() -> i64 { 2 }\n"
    rows, feedback = [], []
    with tempfile.TemporaryDirectory(prefix="scale01-stale-revision-") as temporary:
        for arm in ("T0", "T1", "N"):
            project = Path(temporary) / arm
            for name, data in baseline.items():
                destination = project / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(data)
            evaluator = RecordedEvaluator(sdk, "scale01")
            host = SharedHost(lambda: AgentProcess(args.alva), project / "alva.toml",
                              {"component_modules": allowed, "allow_component_externs": True},
                              project_source_loader(project / "alva.toml"), evaluator, projection="compact_multiline")
            service = ToolService(arm, host, compiler, lambda text: tokenizer.encode(text, add_special_tokens=False).ids)
            row = {"arm": arm, "passed": False}
            try:
                view = service.call("open_project", {})["feedback"]["view_id"]
                original_revision = host.view["base_revision"]
                source_digest = snapshot_digest(host._load_sources())
                replacement = {"path": path, "old": baseline[path].decode(), "new": baseline[path].decode() + candidate_source}
                edit = {"kind": "add_function", "target": module + "." + helper, "source": candidate_source}
                prepared = service.call("prepare_change", {"view_id": view,
                    **({"edits": [edit]} if arm == "N" else {"replacements": [replacement]})})
                if prepared["status"] != "PREPARED":
                    raise RuntimeError("Public stale-proposal candidate failed to prepare")
                # This is a trusted fault injection, outside the model's tools.
                writer = AgentProcess(args.alva)
                try:
                    begun = native_call(writer, "begin_transaction", project=str(project / "alva.toml"))
                    native_call(writer, "stage_declarations", transaction_id=begun["transaction_id"], modules=allowed,
                                edits=[{"kind": "add_function", "target": module + "." + external_helper, "source": external_source}])
                    native_call(writer, "check_transaction", transaction_id=begun["transaction_id"])
                    committed = native_call(writer, "commit_transaction", transaction_id=begun["transaction_id"])
                finally:
                    writer.close()
                external_revision = current_head(args.alva, project)
                before_failed_publish = disk_snapshot(project)
                try:
                    rejected = service.call("publish_change", {"proposal_id": prepared["feedback"]["proposal_id"]})
                    row["publish_status"] = rejected["status"]
                    row["model_content"] = rejected["content"]
                    row["feedback_sha256"] = hashlib.sha256(rejected["content"].encode()).hexdigest()
                    feedback.append(rejected["content"])
                except InfrastructureFault:
                    # Never recode uncertain publication as an ordinary failure.
                    row["publish_status"] = "UNKNOWN"
                    feedback.append("UNKNOWN")
                after_revision = current_head(args.alva, project)
                row.update({"base_revision": original_revision, "external_revision": external_revision,
                            "external_commit_revision": committed["revision"], "current_revision": after_revision,
                            "source_unchanged": source_digest == snapshot_digest(host._load_sources()),
                            "authority_unchanged_after_rejected_publish": before_failed_publish == disk_snapshot(project),
                            "evaluation_runs": host.work["evaluation_runs"]})
                row["passed"] = (row["publish_status"] == "PUBLISH_REJECTED"
                                 and original_revision != external_revision == committed["revision"] == after_revision
                                 and row["source_unchanged"] and row["authority_unchanged_after_rejected_publish"])
                rows.append(row)
            finally:
                service.close()
    same_feedback = len(set(feedback)) == 1 and feedback[0] != "UNKNOWN"
    return {"zero_model_calls": True, "private_tasks_read": False,
            "compiler_sha256": hashlib.sha256(args.alva.read_bytes()).hexdigest(),
            "arms": rows, "identical_model_feedback": same_feedback,
            "passed": same_feedback and all(row["passed"] for row in rows)}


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
