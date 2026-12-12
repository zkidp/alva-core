"""Single delivered-map developmental run with paired map accounting."""
import argparse
import copy
import importlib.util
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
DEV03_PATH = HERE.parent / "wf-02-common-dev-03" / "run_single_development.py"
CONFIG_PATH = HERE / "CONFIG.json"
MAP_PATH = HERE / "SEMANTIC-PROGRAM-MAP.json"
MAP_MANIFEST_PATH = HERE / "SEMANTIC-PROGRAM-MAP-MANIFEST.json"


def load_exact(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError("EXPLICIT_MODULE_SPEC_FAILED:" + str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


DEV03 = load_exact("wf02_common_dev03_reused_by_dev04", DEV03_PATH)
COMMON_RUNNER = DEV03.COMMON_RUNNER
ORIGINAL_COUNTER = DEV03.ORIGINAL_COUNTER
ORIGINAL_PRIMER_HISTORY = DEV03.initial_history_with_primer


def map_bytes():
    return MAP_PATH.read_bytes()


def map_text():
    return map_bytes().decode("utf-8")


def map_block(initial_revision):
    return (f"PROGRAM MAP FOR INITIAL SOURCE REVISION {initial_revision}\n"
            "After source edits this map may be stale.\n" + map_text())


def initial_history_with_map(config, initial_revision):
    manifest = json.loads(MAP_MANIFEST_PATH.read_text(encoding="utf-8"))
    if initial_revision != manifest["source_revision"]:
        raise RuntimeError("MAP_SOURCE_REVISION_MISMATCH")
    history = ORIGINAL_PRIMER_HISTORY(config, initial_revision)
    history[0]["content"] += "\n\n" + map_block(initial_revision)
    return history


def without_map(response_body):
    stripped = copy.deepcopy(response_body)
    found = 0
    for item in stripped.get("input", []):
        if isinstance(item, dict) and item.get("role") == "system" and isinstance(item.get("content"), str):
            marker = "\n\nPROGRAM MAP FOR INITIAL SOURCE REVISION "
            if marker in item["content"]:
                item["content"] = item["content"][:item["content"].index(marker)]
                found += 1
    if found != 1:
        raise RuntimeError("PROGRAM_MAP_BLOCK_COUNT_MISMATCH")
    return stripped


class PairedMapInputTokenCounter:
    def __init__(self, endpoint, estimate_bytes_per_token=1, timeout=30):
        self.inner = ORIGINAL_COUNTER(endpoint, estimate_bytes_per_token, timeout)

    @property
    def external_calls(self):
        return self.inner.external_calls

    def count(self, response_body, authorization):
        with_map = self.inner.count(response_body, authorization)
        without = self.inner.count(without_map(response_body), authorization)
        difference = with_map["input_tokens"] - without["input_tokens"]
        if difference < 0:
            raise RuntimeError("NEGATIVE_MAP_INPUT_DIFFERENCE")
        return {
            **with_map,
            "map_accounting": {
                "method": "PAIRED_IDENTICAL_REQUEST_MINUS_EXACT_DELIVERED_MAP_BLOCK",
                "with_map_input_tokens": with_map["input_tokens"],
                "without_map_input_tokens": without["input_tokens"],
                "incremental_map_input_tokens": difference,
                "with_map_kind": with_map["kind"],
                "without_map_kind": without["kind"],
                "without_map_external_call_succeeded": without["external_call_succeeded"],
                "without_map_external_call_failure": without.get("external_call_failure"),
            },
        }


def configure(config):
    workflow, workflow_path = DEV03.DEV02.bind_operative_workflow(config)
    manifest = json.loads(MAP_MANIFEST_PATH.read_text(encoding="utf-8"))
    if DEV03.DEV02.sha(MAP_PATH) != config["semantic_map"]["sha256"]:
        raise RuntimeError("MAP_SHA256_MISMATCH")
    if len(map_bytes()) != config["semantic_map"]["utf8_bytes"]:
        raise RuntimeError("MAP_BYTE_COUNT_MISMATCH")
    if manifest["map_sha256"] != config["semantic_map"]["sha256"]:
        raise RuntimeError("MAP_MANIFEST_SHA256_MISMATCH")
    COMMON_RUNNER.initial_history = initial_history_with_map
    COMMON_RUNNER.budget.InputTokenCounter = PairedMapInputTokenCounter
    return workflow, workflow_path


def trajectory_metrics(evidence, core, config):
    response_usage = {}
    cumulative = 0
    for path in sorted(evidence.glob("response-accounting-*.json")):
        ordinal = int(path.stem.rsplit("-", 1)[1])
        response_usage[ordinal] = cumulative
        cumulative += json.loads(path.read_text())["actual_usage"]["total_tokens"]
    records = []
    for path in sorted(evidence.glob("tool-*.json")):
        row = json.loads(path.read_text())
        parts = path.stem.split("-")
        records.append((int(parts[1]), row))
    first_edit = next(((ordinal, row) for ordinal, row in records if row["call"]["name"] == "edit"), None)
    source_payload_bytes = 0
    cutoff = first_edit[0] if first_edit else None
    for ordinal, row in records:
        if cutoff is not None and ordinal >= cutoff:
            continue
        if row["call"]["name"] == "read" and row["response"].get("ok") is True:
            payload = row["response"].get("result", {})
            if isinstance(payload, dict) and isinstance(payload.get("text"), str):
                source_payload_bytes += len(payload["text"].encode("utf-8"))
        if row["call"]["name"] == "search" and row["response"].get("ok") is True:
            payload = row["response"].get("result", [])
            if isinstance(payload, list):
                source_payload_bytes += sum(len(hit.get("text", "").encode("utf-8"))
                                            for hit in payload if isinstance(hit, dict))
    names = DEV03.DEV02.git(core, "ls-tree", "-r", "--name-only", config["application_commit"],
                            "examples/build_system").splitlines()
    initial_source_bytes = sum(len(subprocess.check_output(
        ["git", "-C", str(core), "show", f"{config['application_commit']}:{name}"])) for name in names)
    initial_source_bytes += (RESEARCH / "studies/wf-02-source-observation/TASKS.md").stat().st_size
    return {
        "first_edit_request_ordinal": first_edit[0] if first_edit else None,
        "actual_total_tokens_before_first_edit_request": response_usage.get(first_edit[0]) if first_edit else None,
        "source_payload_bytes_before_first_edit_request": source_payload_bytes,
        "initial_source_authority_bytes": initial_source_bytes,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--credential-file", required=True)
    parser.add_argument("--evidence", required=True)
    args = parser.parse_args()
    core, binary, evidence = Path(args.core).resolve(), Path(args.binary).resolve(), Path(args.evidence).resolve()
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    workflow, workflow_path = configure(config)
    DEV03.DEV02.preflight(config, core, binary)
    match = re.search(r"sk-[A-Za-z0-9_-]+", Path(args.credential_file).read_text())
    if not match:
        raise RuntimeError("CREDENTIAL_NOT_FOUND")
    result = COMMON_RUNNER.run(copy.deepcopy(config), core, binary, evidence, match.group())
    counts = []
    for path in sorted(evidence.glob("input-count-*.json")):
        row = json.loads(path.read_text(encoding="utf-8"))
        counts.append({"record": path.name, **row["map_accounting"]})
    COMMON_RUNNER.save(evidence / "map-accounting.json", {
        "map_path": config["semantic_map"]["repository_relative_path"],
        "map_sha256": config["semantic_map"]["sha256"],
        "map_utf8_bytes": config["semantic_map"]["utf8_bytes"],
        "per_request": counts,
        "paired_input_count_external_calls": result["metrics"]["input_token_counter_external_calls"],
    })
    COMMON_RUNNER.save(evidence / "trajectory-derived.json", trajectory_metrics(evidence, core, config))
    COMMON_RUNNER.save(evidence / "operative-binding.json", {
        "run_id": config["slot"]["id"],
        "research_execution_commit": DEV03.DEV02.git(RESEARCH, "rev-parse", "HEAD"),
        "core_commit": config["core_commit"], "binary_sha256": config["binary_sha256"],
        "workflow_absolute_path": str(workflow_path), "workflow_sha256": DEV03.DEV02.sha(workflow_path),
        "execute_call_file": str(Path(workflow.execute_call.__code__.co_filename).resolve()),
        "primer_absolute_path": str(DEV03.PRIMER_PATH.resolve()), "primer_sha256": DEV03.DEV02.sha(DEV03.PRIMER_PATH),
        "map_absolute_path": str(MAP_PATH.resolve()), "map_sha256": DEV03.DEV02.sha(MAP_PATH),
    })
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
