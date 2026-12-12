"""Execute the single authorized non-scientific RR-01-I1 provider schema canary."""

from __future__ import annotations

import argparse
from datetime import datetime, timezone
import json
from pathlib import Path
import re
import subprocess
import time
import urllib.error
import urllib.request

import runtime_i1 as i1


HERE = Path(__file__).resolve().parent


def git(*args: str) -> str:
    return subprocess.run(["git", "-C", str(i1.REPO), *args], check=True, capture_output=True, text=True).stdout.strip()


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--private-root", type=Path, required=True)
    parser.add_argument("--credential-file", type=Path, required=True)
    args = parser.parse_args()
    if args.private_root.exists():
        raise RuntimeError("CANARY_PRIVATE_ROOT_ALREADY_EXISTS")
    binding = json.loads((HERE / "INPUT-BINDINGS-I1.json").read_text(encoding="utf-8"))
    if git("branch", "--show-current") != binding["branch"] or git("status", "--porcelain=v1"):
        raise RuntimeError("CANARY_GIT_NOT_CLEAN_OR_WRONG_BRANCH")
    remote = git("ls-remote", "origin", f"refs/heads/{binding['branch']}").split("\t")[0]
    if remote != git("rev-parse", "HEAD"):
        raise RuntimeError("CANARY_ORIGIN_NOT_HEAD")
    for relative, expected in binding["execution_code_hashes"].items():
        if i1.sha_bytes((i1.REPO / relative).read_bytes()) != expected:
            raise RuntimeError("CANARY_CODE_DRIFT:" + relative)
    match = re.search(r"sk-[A-Za-z0-9_-]+", args.credential_file.read_text(encoding="utf-8"))
    if not match:
        raise RuntimeError("CREDENTIAL_NOT_FOUND")
    body = {
        "model": binding["execution"]["model"],
        "reasoning": {"effort": binding["execution"]["reasoning"]},
        "input": [
            {"role": "system", "content": "This is a non-scientific API schema compatibility canary. Do not call tools."},
            {"role": "user", "content": "Acknowledge schema receipt briefly without using a tool."},
        ],
        "tools": i1.tool_definitions(),
        "tool_choice": "none",
        "parallel_tool_calls": False,
        "store": False,
        "stream": False,
        "background": False,
        "truncation": "disabled",
        "include": ["reasoning.encrypted_content"],
        "max_output_tokens": 256,
    }
    wire = i1.canonical(body)
    args.private_root.mkdir(parents=True, exist_ok=False)
    (args.private_root / "request.json").write_bytes(wire)
    request = urllib.request.Request(binding["execution"]["responses_endpoint"], data=wire, headers={"Authorization": "Bearer " + match.group(), "Content-Type": "application/json"})
    started = time.monotonic()
    try:
        with urllib.request.urlopen(request, timeout=binding["execution"]["limits"]["request_timeout_seconds"]) as stream:
            status = stream.status
            raw = stream.read()
        (args.private_root / "response.json").write_bytes(raw)
        response = json.loads(raw)
        accepted = status == 200 and response.get("status") == "completed"
        usage = response.get("usage")
        report = {"schema": "alva.rr01.i1.provider-schema-canary.v1", "accepted": accepted, "http_status": status, "provider_status": response.get("status"), "response_id": response.get("id"), "model": response.get("model"), "usage": usage, "request_sha256": i1.sha_bytes(wire), "response_sha256": i1.sha_bytes(raw), "old_schema_sha256": binding["old_common_tool_schema_sha256"], "new_schema_sha256": binding["common_tool_schema_i1_sha256"], "scientific": False, "contains_rr_task": False, "contains_task_operation": False, "contains_arm_information": False, "tool_choice": "none", "seconds": time.monotonic() - started, "executed_at": datetime.now(timezone.utc).isoformat()}
    except urllib.error.HTTPError as error:
        raw = error.read()
        (args.private_root / "error.bin").write_bytes(raw)
        report = {"schema": "alva.rr01.i1.provider-schema-canary.v1", "accepted": False, "http_status": error.code, "error_sha256": i1.sha_bytes(raw), "request_sha256": i1.sha_bytes(wire), "old_schema_sha256": binding["old_common_tool_schema_sha256"], "new_schema_sha256": binding["common_tool_schema_i1_sha256"], "scientific": False, "seconds": time.monotonic() - started, "executed_at": datetime.now(timezone.utc).isoformat()}
    (HERE / "PROVIDER-SCHEMA-CANARY.json").write_text(json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"accepted": report["accepted"], "http_status": report["http_status"]}))
    return 0 if report["accepted"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
