"""Explicitly bound WF02-COMMON-DEV-02 runner; schedules exactly one run."""
import argparse
import copy
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import subprocess


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
COMMON = HERE.parent / "wf-02-common-workflow-repair"
CONFIG_PATH = HERE / "CONFIG.json"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def git(repo, *args):
    return subprocess.check_output(["git", "-C", str(repo), *args]).decode().strip()


def load_exact(module_name, path):
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise RuntimeError("EXPLICIT_MODULE_SPEC_FAILED:" + str(path))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


COMMON_RUNNER = load_exact("wf02_common_runner_dev02", COMMON / "run_single_development.py")


def bind_operative_workflow(config):
    binding = config["operative_workflow"]
    relative = Path(binding["repository_relative_path"])
    path = (RESEARCH / relative).resolve()
    if path.as_posix() != binding["execution_absolute_path"]:
        raise RuntimeError("WORKFLOW_ABSOLUTE_PATH_MISMATCH")
    if sha(path) != binding["sha256"]:
        raise RuntimeError("WORKFLOW_SHA256_MISMATCH")
    module = load_exact("wf02_tool_result_delivery_repair_operative", path)
    if Path(module.execute_call.__code__.co_filename).resolve() != path:
        raise RuntimeError("EXECUTE_CALL_PROVENANCE_MISMATCH")
    COMMON_RUNNER.workflow = module
    return module, path


def preflight(config, core, binary):
    if git(core, "rev-parse", "HEAD") != config["core_commit"]:
        raise RuntimeError("CORE_COMMIT_MISMATCH")
    if sha(binary) != config["binary_sha256"]:
        raise RuntimeError("BINARY_SHA256_MISMATCH")
    if git(RESEARCH, "merge-base", "--is-ancestor", config["research_commit"], "HEAD"):
        raise RuntimeError("RESEARCH_START_NOT_ANCESTOR")
    for repo in (core, RESEARCH):
        if git(repo, "status", "--porcelain"):
            raise RuntimeError("WORKTREE_NOT_CLEAN")
        if git(repo, "rev-parse", "HEAD") != git(repo, "rev-parse", "@{upstream}"):
            raise RuntimeError("ORIGIN_MISMATCH")
    for name, expected in config["bindings"].items():
        path = core / name[5:] if name.startswith("core:") else RESEARCH / name
        if sha(path) != expected:
            raise RuntimeError("BINDING_MISMATCH:" + name)
    workflow, workflow_path = bind_operative_workflow(config)
    return workflow, workflow_path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--credential-file", required=True)
    parser.add_argument("--evidence", required=True)
    args = parser.parse_args()
    core, binary = Path(args.core).resolve(), Path(args.binary).resolve()
    evidence = Path(args.evidence).resolve()
    config = json.loads(CONFIG_PATH.read_text(encoding="utf-8"))
    workflow, workflow_path = preflight(config, core, binary)
    match = re.search(r"sk-[A-Za-z0-9_-]+", Path(args.credential_file).read_text())
    if not match:
        raise RuntimeError("CREDENTIAL_NOT_FOUND")
    result = COMMON_RUNNER.run(copy.deepcopy(config), core, binary, evidence, match.group())
    execution_commit = git(RESEARCH, "rev-parse", "HEAD")
    COMMON_RUNNER.save(evidence / "operative-binding.json", {
        "run_id": config["slot"]["id"],
        "research_start_commit": config["research_commit"],
        "research_execution_commit": execution_commit,
        "core_commit": config["core_commit"],
        "binary_sha256": config["binary_sha256"],
        "workflow_repository_relative_path": config["operative_workflow"]["repository_relative_path"],
        "workflow_absolute_path": str(workflow_path),
        "workflow_sha256": sha(workflow_path),
        "execute_call_module": workflow.execute_call.__module__,
        "execute_call_file": str(Path(workflow.execute_call.__code__.co_filename).resolve()),
    })
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
