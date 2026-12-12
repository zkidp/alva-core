"""Make the single authorized input-token count call for the exact outline."""
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re

HERE = Path(__file__).resolve().parent


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--credential-file", required=True)
    args = parser.parse_args()
    config = json.loads((HERE / "CONFIG.json").read_text(encoding="utf-8"))
    text = (HERE / "PROJECT-OUTLINE.txt").read_text(encoding="utf-8")
    match = re.search(r"sk-[A-Za-z0-9_-]+", Path(args.credential_file).read_text(encoding="utf-8"))
    if not match:
        raise RuntimeError("CREDENTIAL_NOT_FOUND")
    budget = load("clmech03_budget", HERE.parent / "wf-02-common-workflow-repair" / "budget.py")
    body = {"model": config["model"], "input": [{"role": "system", "content": text}]}
    counter = budget.InputTokenCounter(config["input_token_counter"]["endpoint"],
        config["input_token_counter"]["estimate_bytes_per_token"], config["input_token_counter"]["timeout_seconds"])
    result = counter.count(body, match.group())
    if result.get("kind") != "MEASURED_API_COUNT" or not result.get("external_call_succeeded"):
        raise RuntimeError("OUTLINE_PROVIDER_COUNT_NOT_MEASURED")
    manifest = json.loads((HERE / "PROJECTION.json").read_text(encoding="utf-8"))
    manifest.update({"status": "GENERATED_AND_PROVIDER_COUNTED", "outline_provider_tokens": result["input_tokens"],
                     "token_count_method": result["method"], "token_count_external_calls": counter.external_calls,
                     "token_count_request_sha256": hashlib.sha256(budget.canonical_bytes(body)).hexdigest(),
                     "token_count_fallback": False})
    (HERE / "PROJECTION.json").write_text(json.dumps(manifest, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"outline_provider_tokens": result["input_tokens"], "external_calls": counter.external_calls}, indent=2))


if __name__ == "__main__":
    main()
