"""Zero-model baseline and publication check using the actual H3 service."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import tempfile

from integrations.benchmark_runtime_v2.sandbox import SDK
from integrations.codex.maintenance_host import AgentProcess, project_source_loader
from replay_s1 import RecordedEvaluator, project_files
from run_service_witnesses import checked_prompt_bindings
from shared_pipeline import CompilerDrafts, SharedHost
from tool_service import ToolService


BASE = ('module m version "1";\nexport f, Sample, base_only;\n'
        'type Sample = record { original_field: i64 };\n'
        'fn base_only() -> i64 pure { 17 }\nfn f(x: i64) -> i64 pure { x + 1 }\n')
CANDIDATE = BASE.replace("base_only", "draft_only").replace("original_field", "draft_field").replace("x + 1", "x + 99")
MANIFEST = '[project]\nname="h4repair"\n[modules]\nm="m.alva"\n'


def inspect(service, arm):
    def verify(operation, arguments, original, candidate):
        reply = service.call(operation, arguments)
        if original not in reply or candidate in reply:
            raise ValueError(f"{arm}:{operation}:EXPLORATION_STATE_MISMATCH")
        header, _, content = reply.partition("\n")
        handle = re.match(r"code (r\d+) ", header)[1]
        continued = service.call("continue_result", {"handle": handle, "offset": 1})
        if continued.partition("\n")[2] != content[1:]:
            raise ValueError(f"{arm}:{operation}:PAGINATION_STATE_MISMATCH")

    if arm == "N":
        verify("read_target", {"function": "m.f"}, "x + 1", "x + 99")
        verify("read_type", {"name": "m.Sample"}, "original_field", "draft_field")
        verify("search_functions", {"query": "base_only"}, "base_only", "draft_only")
        absent = service.call("search_functions", {"query": "draft_only"}).partition("\n")[2]
        if "draft_only" in absent:
            raise ValueError("N_SEARCH_LEAKED_STAGED_DECLARATION")
    else:
        verify("read", {"path": "m.alva", "start": 1, "count": 5}, "x + 1", "x + 99")
        verify("search", {"pattern": "base_only"}, "base_only", "draft_only")
        if arm == "T1":
            verify("outline", {"module": "m"}, "base_only", "draft_only")
            verify("definition", {"symbol": "m.base_only"}, "base_only", "draft_only")


def run(args):
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(args.tokenizer))
    bindings = checked_prompt_bindings(args.h3_prompts, args.tokenizer,
        lambda text: tokenizer.encode(text, add_special_tokens=False).ids)
    sdk = SDK(args.alva, args.toolchain, args.registry)
    compiler = CompilerDrafts(args.alva)
    rows = {}
    for arm in ("T0", "T1", "N"):
        with tempfile.TemporaryDirectory(prefix="alva-h4-repair-") as temp:
            root = Path(temp)
            project = root / "alva.toml"
            project.write_bytes(MANIFEST.encode())
            (root / "m.alva").write_bytes(BASE.encode())
            evaluator = RecordedEvaluator(sdk, "h4repair",
                assertions="#[test] fn candidate_behavior() { assert_eq!(crate::m::f(1), 100); }")
            host = SharedHost(lambda: AgentProcess(args.alva), project, {"component_modules": ["m"]},
                              project_source_loader(project), evaluator, projection="compact_multiline")
            service = ToolService(arm, host, compiler, project_files(root))
            edit = ({"edits": [{"kind": "module", "target": "m", "source": CANDIDATE}]} if arm == "N" else
                    {"replacements": [{"path": "m.alva", "old": BASE, "new": CANDIDATE}]})
            def call(name, arguments):
                return json.loads(service.call(name, arguments))
            def prepare(change):
                view = call("revision", {})["view_id"]
                return call("prepare_change", {"view_id": view, **change})
            try:
                if arm != "N":
                    inspect(service, arm)
                prepared = prepare(edit)
                if prepared["status"] != "PREPARED":
                    raise ValueError(f"{arm}:PREPARE_FAILED:{prepared}")
                if arm == "N" and (service._reader is not None or
                                    "99" not in json.dumps(host._call("read_function", function="m.f"))):
                    raise ValueError("N_PREPARE_FIRST_DRAFT_CONTROL_FAILED")
                inspect(service, arm)
                if call("check", {})["status"] != "PASS":
                    raise ValueError(f"{arm}:DRAFT_CHECK_FAILED")
                if call("test", {})["status"] != "PREPARED":
                    raise ValueError(f"{arm}:DRAFT_TEST_FAILED")
                if arm == "N":
                    inspect(service, arm)
                wrong = CANDIDATE.replace("x + 99", "x + 98")
                bad = ({"edits": [{"kind": "module", "target": "m", "source": wrong}]} if arm == "N" else
                       {"replacements": [{"path": "m.alva", "old": BASE, "new": wrong}]})
                if prepare(bad)["status"] != "VALIDATION_FAILED":
                    raise ValueError(f"{arm}:VALIDATION_REJECTION_REQUIRED")
                inspect(service, arm)
                if arm == "N":
                    if prepare(edit)["status"] != "PREPARED":
                        raise ValueError("N_CANDIDATE_NOT_STAGED_BEFORE_RESET")
                    clock, pinned = host.clock, service._baseline_revision
                    try:
                        host.clock = lambda: clock() + 10**9
                        inspect(service, arm)
                        if service._baseline_revision != pinned:
                            raise ValueError("N_BASELINE_DRIFT_AFTER_RESET")
                    finally:
                        host.clock = clock
                prepared = prepare(edit)
                published = call("publish_change", {"proposal_id": prepared["proposal_id"]})
                if published["status"] != "PUBLISHED" or not published["fresh_authority_matches"]:
                    raise ValueError(f"{arm}:PUBLICATION_NOT_REOPENED")
                rows[arm] = {"binding_sha256": bindings[arm][0], "baseline_phases": 4 if arm == "N" else 3,
                             "prepare_before_first_read": arm == "N", "view_expiry_reset": arm == "N",
                             "check": "PASS", "test": "PASS", "published_revision": published["commit"]["revision"]}
            finally:
                service.close()
    if len({value["published_revision"] for value in rows.values()}) != 1:
        raise ValueError("PUBLISHED_REVISIONS_DIFFER")
    return {"model_calls": 0, "compiler_sha256": hashlib.sha256(args.alva.read_bytes()).hexdigest(), "arms": rows}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("alva", "toolchain", "registry", "h3-prompts", "tokenizer", "output"):
        parser.add_argument("--" + name, type=Path, required=True)
    args = parser.parse_args()
    result = run(args)
    with args.output.open("x", encoding="utf-8") as out:
        json.dump(result, out, indent=2)
        out.write("\n")
