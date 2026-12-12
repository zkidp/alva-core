"""Deterministic package/boundary validation; no provider or model calls."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
PARENT = "e8fda2cd69e15bf7155eeb35410c9833d4b4d4c0"
CORE = "2155aee86bc93b824d9ac6c57c51c2f72e519e25"
CORE_PARENT = "368d6477222cc11f0870295f7e2175241b9d9a01"
OLD_CONFIG_SHA = "03bb9eae70b5b73925798f06f9f70fb0a854eaedcbc22fb059d555abaf458eb5"


def command(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args]).decode().strip()


def blob(repo, spec):
    return subprocess.check_output(["git", "-C", str(repo), "show", spec])


def digest(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    args = parser.parse_args()
    core = Path(args.core).resolve()
    config = json.loads((HERE / "SINGLE-W02-1-T-CONFIG.json").read_text())
    head = command(RESEARCH, "rev-parse", "HEAD")
    staged = head == PARENT
    changed = command(RESEARCH, "diff", "--cached" if staged else PARENT + "..HEAD", "--name-only").splitlines()
    assert changed and all(path.startswith("studies/wf-02-common-workflow-repair/") for path in changed)
    assert not command(RESEARCH, "diff", "--name-only", PARENT, "--", "studies/wf-02-source-observation")
    assert digest(blob(RESEARCH, PARENT + ":studies/wf-02-source-observation/EXECUTION-CONFIG.json")) == OLD_CONFIG_SHA
    assert command(core, "rev-parse", "HEAD") == CORE
    assert command(core, "rev-parse", "HEAD^") == CORE_PARENT
    assert command(core, "diff", "--name-only", CORE_PARENT + ".." + CORE).splitlines() == [
        "docs/WF-02-SOURCE-WORKBENCH.md", "scripts/source_workbench.py",
        "tests/runtime/source_workbench_test.py"]
    assert config["research_parent"] == PARENT and config["core_commit"] == CORE
    assert config["binary_source_commit"] == CORE
    old = json.loads(blob(RESEARCH, PARENT + ":studies/wf-02-source-observation/EXECUTION-CONFIG.json"))
    limits = config["limits"]
    assert config["model"] == old["model"] and config["reasoning"] == old["reasoning"]
    assert limits["max_generation_requests"] <= old["max_requests"]
    assert limits["max_tool_calls"] <= old["max_tool_calls"]
    assert limits["total_token_budget"] <= old["total_token_admission"]
    assert limits["max_output_tokens"] <= old["max_output_tokens"]
    assert limits["max_request_bytes"] <= old["max_request_bytes"]
    assert limits["wall_seconds"] <= old["wall_seconds"]
    for name, expected in config["bindings"].items():
        if name.startswith("core:"):
            actual = blob(core, CORE + ":" + name[5:])
        else:
            path = (HERE / name).resolve().relative_to(RESEARCH).as_posix()
            actual = blob(RESEARCH, (":" if staged and path.startswith("studies/wf-02-common-workflow-repair/") else (head + ":")) + path)
        assert digest(actual) == expected, name
    result = {
        "status": "PASS", "research_parent": PARENT, "core_commit": CORE,
        "historical_wf02_changed_files": 0, "new_package_files": len(changed),
        "core_changed_files": 3, "single_slot": config["slot"],
        "limits_not_expanded": True, "model_calls_executed": 0,
    }
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
