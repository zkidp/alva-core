"""Single T+PRIMER familiarity control with paired input-count accounting."""
import argparse
import copy
import importlib.util
import json
from pathlib import Path
import re


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
DEV02_PATH = HERE.parent / "wf-02-common-dev-02" / "run_single_development.py"
CONFIG_PATH = HERE / "CONFIG.json"
PRIMER_PATH = HERE / "ALVA-LANGUAGE-PRIMER.txt"


def load_exact(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError("EXPLICIT_MODULE_SPEC_FAILED:" + str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


DEV02 = load_exact("wf02_common_dev02_reused_by_dev03", DEV02_PATH)
COMMON_RUNNER = DEV02.COMMON_RUNNER
ORIGINAL_INITIAL_HISTORY = COMMON_RUNNER.initial_history
ORIGINAL_COUNTER = COMMON_RUNNER.budget.InputTokenCounter


def primer_bytes():
    return PRIMER_PATH.read_bytes()


def primer_text():
    return primer_bytes().decode("utf-8")


def initial_history_with_primer(config, initial_revision):
    history = ORIGINAL_INITIAL_HISTORY(config, initial_revision)
    history[0]["content"] += "\n\n" + primer_text()
    return history


def without_primer(response_body):
    stripped = copy.deepcopy(response_body)
    found = 0
    for item in stripped.get("input", []):
        if isinstance(item, dict) and item.get("role") == "system" and isinstance(item.get("content"), str):
            suffix = "\n\n" + primer_text()
            if item["content"].endswith(suffix):
                item["content"] = item["content"][:-len(primer_text())]
                found += 1
    if found != 1:
        raise RuntimeError("PRIMER_BLOCK_COUNT_MISMATCH")
    return stripped


class PairedPrimerInputTokenCounter:
    def __init__(self, endpoint, estimate_bytes_per_token=1, timeout=30):
        self.inner = ORIGINAL_COUNTER(endpoint, estimate_bytes_per_token, timeout)

    @property
    def external_calls(self):
        return self.inner.external_calls

    def count(self, response_body, authorization):
        with_primer = self.inner.count(response_body, authorization)
        without = self.inner.count(without_primer(response_body), authorization)
        difference = with_primer["input_tokens"] - without["input_tokens"]
        if difference < 0:
            raise RuntimeError("NEGATIVE_PRIMER_INPUT_DIFFERENCE")
        return {
            **with_primer,
            "primer_accounting": {
                "method": "PAIRED_IDENTICAL_REQUEST_MINUS_EXACT_PRIMER_BYTES",
                "with_primer_input_tokens": with_primer["input_tokens"],
                "without_primer_input_tokens": without["input_tokens"],
                "incremental_primer_input_tokens": difference,
                "with_primer_kind": with_primer["kind"],
                "without_primer_kind": without["kind"],
                "without_primer_external_call_succeeded": without["external_call_succeeded"],
                "without_primer_external_call_failure": without.get("external_call_failure"),
            },
        }


def configure(config):
    workflow, workflow_path = DEV02.bind_operative_workflow(config)
    if DEV02.sha(PRIMER_PATH) != config["primer"]["sha256"]:
        raise RuntimeError("PRIMER_SHA256_MISMATCH")
    if len(primer_bytes()) != config["primer"]["utf8_bytes"]:
        raise RuntimeError("PRIMER_BYTE_COUNT_MISMATCH")
    COMMON_RUNNER.initial_history = initial_history_with_primer
    COMMON_RUNNER.budget.InputTokenCounter = PairedPrimerInputTokenCounter
    return workflow, workflow_path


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
    DEV02.preflight(config, core, binary)
    match = re.search(r"sk-[A-Za-z0-9_-]+", Path(args.credential_file).read_text())
    if not match:
        raise RuntimeError("CREDENTIAL_NOT_FOUND")
    result = COMMON_RUNNER.run(copy.deepcopy(config), core, binary, evidence, match.group())
    counts = []
    for path in sorted(evidence.glob("input-count-*.json")):
        row = json.loads(path.read_text(encoding="utf-8"))
        counts.append({"record": path.name, **row["primer_accounting"]})
    COMMON_RUNNER.save(evidence / "primer-accounting.json", {
        "primer_path": config["primer"]["repository_relative_path"],
        "primer_sha256": config["primer"]["sha256"],
        "primer_utf8_bytes": config["primer"]["utf8_bytes"],
        "per_request": counts,
        "paired_input_count_external_calls": result["metrics"]["input_token_counter_external_calls"],
    })
    COMMON_RUNNER.save(evidence / "operative-binding.json", {
        "run_id": config["slot"]["id"],
        "research_execution_commit": DEV02.git(RESEARCH, "rev-parse", "HEAD"),
        "core_commit": config["core_commit"], "binary_sha256": config["binary_sha256"],
        "workflow_absolute_path": str(workflow_path), "workflow_sha256": DEV02.sha(workflow_path),
        "execute_call_file": str(Path(workflow.execute_call.__code__.co_filename).resolve()),
        "primer_absolute_path": str(PRIMER_PATH.resolve()), "primer_sha256": DEV02.sha(PRIMER_PATH),
    })
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
