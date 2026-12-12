"""Real three-arm baseline/candidate state isolation probe on public S1 only."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import tomllib

from integrations.benchmark_runtime_v2.sandbox import SDK
from integrations.codex.maintenance_host import AgentProcess, project_source_loader
from replay_s1 import RecordedEvaluator, project_files
from shared_pipeline import CompilerDrafts, SharedHost
from local_tool_service import ToolService


def body(response):
    return response["content"].split("\n", 1)[1]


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
    helper = "wp3stateprobehelper42865"
    valid = "\nfn " + helper + "() -> i64 { 1 }\n"
    malformed = "\nfn " + helper + "() -> i64 { @ }\n"
    if any(helper.encode() in value for value in baseline.values()):
        raise ValueError("Probe helper collides with public baseline")
    rows = []
    with tempfile.TemporaryDirectory(prefix="scale01-state-") as temporary:
        for arm in ("T0", "T1", "N"):
            project = Path(temporary) / arm
            for name, data in baseline.items():
                destination = project / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(data)
            evaluator = RecordedEvaluator(sdk, "scale01")
            host = SharedHost(lambda: AgentProcess(args.alva), project / "alva.toml",
                              {"component_modules": allowed, "allow_component_externs": True},
                              project_source_loader(project / "alva.toml"), evaluator,
                              projection="compact_multiline")
            service = ToolService(arm, host, compiler, lambda text: tokenizer.encode(text, add_special_tokens=False).ids)
            try:
                opened = service.call("open_project", {})
                view = opened["feedback"]["view_id"]
                original_expiry = service.read_view["expires"]
                def prepare(source):
                    replacement = {"path": path, "old": baseline[path].decode(), "new": baseline[path].decode() + source}
                    edit = {"kind": "add_function", "target": module + "." + helper, "source": source}
                    return service.call("prepare_change", {"view_id": view,
                        **({"edits": [edit]} if arm == "N" else {"replacements": [replacement]})})
                def search():
                    return service.call("search_functions", {"query": helper, "mode": "name"}) if arm == "N" else service.call("search_text", {"pattern": helper})
                def read():
                    return (service.call("read_target", {"function": module + "." + helper}) if arm == "N" else
                            service.call("read_lines", {"path": path, "start": max(1, len(baseline[path].splitlines()) - 10), "count": 120}))
                initial_search = search()
                initial_read = read()
                prepared = prepare(valid)
                if prepared["status"] != "PREPARED":
                    raise RuntimeError("Public helper failed to prepare")
                proposal = prepared["feedback"]["proposal_id"]
                staged_search = search()
                staged_read = read()
                rejected = prepare(malformed)
                prior_publish = service.call("publish_change", {"proposal_id": proposal})
                failed_search = search()
                failed_read = read()
                repaired = prepare(valid)
                if repaired["status"] != "PREPARED":
                    raise RuntimeError("Original view could not prepare after malformed rejection")
                unchanged_expiry = service.read_view["expires"] == original_expiry and host.view["expires"] == original_expiry
                published = service.call("publish_change", {"proposal_id": repaired["feedback"]["proposal_id"]})
                after_open = service.call("open_project", {})
                after_read = read()
                row = {"arm": arm, "scope_feedback": opened["feedback"],
                       "prepared": prepared["status"], "malformed": rejected["feedback"],
                       "prior_proposal_publish": prior_publish["feedback"],
                       "read_baseline_after_prepared": body(initial_read) == body(staged_read),
                       "search_baseline_after_prepared": body(initial_search) == body(staged_search),
                       "read_baseline_after_rejection": body(initial_read) == body(failed_read),
                       "search_baseline_after_rejection": body(initial_search) == body(failed_search),
                       "same_original_view": view == "v1" and service._handle("v", service.read_view["id"]) == view,
                       "unchanged_expiry": unchanged_expiry, "repaired": repaired["status"],
                       "published": published["status"],
                       "post_publish_open_rejected": after_open["status"] == "REJECTED" and "SESSION_PUBLISHED" in after_open["content"],
                       "post_publish_read_rejected": after_read["status"] == "REJECTED" and "SESSION_PUBLISHED" in after_read["content"],
                       "evaluation_runs": host.work["evaluation_runs"],
                       "published_revision": (published.get("result") or {}).get("commit", {}).get("revision")}
                flags = ("read_baseline_after_prepared", "search_baseline_after_prepared", "read_baseline_after_rejection",
                         "search_baseline_after_rejection", "same_original_view", "unchanged_expiry",
                         "post_publish_open_rejected", "post_publish_read_rejected")
                row["passed"] = (all(row[key] for key in flags) and rejected["status"] == "REJECTED"
                                 and prior_publish["status"] == "REJECTED" and published["status"] == "PUBLISHED"
                                 and row["evaluation_runs"] == 2)
                rows.append(row)
            finally:
                service.close()
    equal_revisions = len({row["published_revision"] for row in rows}) == 1
    return {"zero_model_calls": True, "private_tasks_read": False,
            "compiler_sha256": hashlib.sha256(args.alva.read_bytes()).hexdigest(),
            "arms": rows, "same_published_revision": equal_revisions,
            "passed": equal_revisions and all(row["passed"] for row in rows)}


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
