"""Freeze the registered WP6 inputs on the Linux H3 executor, without HTTP."""
import argparse
import json
from pathlib import Path
import sys
import tomllib

import run_registered as runner
from local_tool_service import canonical


def write(path, value):
    with path.open("x", encoding="utf-8", newline="\n") as output:
        json.dump(value, output, indent=2, ensure_ascii=False)
        output.write("\n")


def create(args):
    if sys.platform != "linux":
        raise ValueError("WP6_REGISTRATION_REQUIRES_LINUX")
    study = runner.HERE.parent
    h7 = runner.read_gates(runner.CURRENT_GATE)["H7"]
    sdk = args.h1 / "sdk"
    assets = args.output.parent
    labels, trees, references = {}, {}, {}

    def file(label, path):
        path = path.resolve()
        labels[label] = {"path": str(path), "sha256": runner.sha(path.read_bytes())}
        return label

    def ref(label, path):
        references[label] = file(label, path)

    def tree(label, path):
        path = path.resolve()
        trees[label] = {"path": str(path), "sha256": runner.tree_hash(path)}
        references[label] = label

    schedule = runner.make_schedule(runner.WP6_PILOTS, ["S1", "S4"], 2, runner.WP6_SEED)
    schedule_file = assets / "WP6-SCHEDULE.json"
    write(schedule_file, schedule)
    schema_file = assets / "H3-SCHEMAS.json"
    write(schema_file, {arm: runner.schemas(arm) for arm in ("T0", "T1", "N")})
    original = tomllib.loads((args.h1 / "original-S1" / "alva.toml").read_text(encoding="utf-8"))
    policy_file = assets / "WP6-POLICY.json"
    write(policy_file, {"component_modules": [name for name in original["modules"] if name != "scale.entry"],
                        "allow_component_externs": True})
    for label, path in {
        "gates": runner.CURRENT_GATE, "o3": runner.O3_PATH, "h3_prompts": runner.H3_PATH,
        "draw": study / "TASK-DRAW.json", "schedule": schedule_file, "schemas": schema_file,
        "policy": policy_file, "binary": sdk / "alva", "archive": args.h1 / "sealed.zip",
        "tokenizer": args.h1 / "tokenizer.json", "language": study.parent / "syntax-01" / "GRAMMAR.md",
        "h3_replay": args.h3_replay, "linux_probe": args.probe,
        "review": study / "H4-INDEPENDENT-REVIEW.md", "o2": runner.O2_PATH,
    }.items():
        ref(label, path)
    tree("toolchain", sdk / "toolchain")
    tree("registry", sdk / "registry")
    tree("python_dependencies", args.h1 / "python")
    h3 = json.loads(runner.H3_PATH.read_bytes())
    prompts = {}
    for arm in ("T0", "T1", "N"):
        prompts[arm] = [file("prompt:" + name, study / "runner" / "h3-prompts" / name)
                        for name in h3["arms"][arm]["system_parts"]]
    corpus = {}
    for size in ("S1", "S4"):
        source = args.h1 / "corpus" / size
        manifest = tomllib.loads((source / "alva.toml").read_text(encoding="utf-8"))
        corpus[size] = {relative: file(size + ":" + relative, source / relative)
                        for relative in ("alva.toml", *manifest["modules"].values())}
    code = (*sorted(runner.HERE.glob("*.py")), *sorted((args.core / "integrations").rglob("*.py")))
    frozen = {
        "study": "SCALE-01", "stage": "WP6", "status": "FROZEN",
        "runner_commit": args.runner_commit, "core_commit": runner.H3_CORE_COMMIT,
        "path_bytes_policy": "Research and Core source inputs are exact Git blob bytes. Binary assets are exact native bytes.",
        "model_version_at_registration": "DeepSeek-V4.1-Flash-1017",
        "files": labels, "trees": trees, **references,
        "code_files": [file("code:" + str(index), path) for index, path in enumerate(code)],
        "python_version": sys.version, "schedule_seed": runner.WP6_SEED, "concurrency": 1,
        "sizes": ["S1", "S4"], "repetitions": 2, "limits": runner.WP6_LIMITS,
        "endpoint": "https://api.deepseek.com/chat/completions", "credential_env": "DEEPSEEK_API_KEY",
        "api_parameters": {"model": "deepseek-flash", "thinking": {"type": "enabled"},
                           "reasoning_effort": "low", "stream": False, "max_tokens": 65536},
        "ledger_id": h7["ledger_id"], "reported_study_cap": runner.CAP,
        "reservation_input_tokens": runner.FLASH_INPUT_BOUND,
        "sealed_archive_sha256": runner.WP2_SEAL_SHA256, "prompts": prompts, "corpus": corpus,
        "claim_limit": "Descriptive pilot of agent cost in highly repetitive codebases.",
    }
    probe = json.loads(args.probe.read_bytes())
    if (probe.get("model_calls") != 0 or probe.get("compiler_sha256") != runner.H3_COMPILER_SHA256 or
            set(probe["arms"]) != {"T0", "T1", "N"} or not probe["arms"]["N"].get("prepare_before_first_read") or
            not probe["arms"]["N"].get("view_expiry_reset")):
        raise ValueError("EXACT_COMPILER_H4_PROBE_REQUIRED")
    write(args.output, frozen)
    digest = runner.sha(args.output.read_bytes())
    verified = runner.validate_run(args.output, digest, runner.CURRENT_GATE)
    first_requests = []
    for entry in verified["schedule"]:
        arm = entry["arm"]
        payload = dict(frozen["api_parameters"], tools=runner.schemas(arm), messages=[
            {"role": "system", "content": verified["prompts"][arm]},
            {"role": "user", "content": verified["public_tasks"][entry["task"]]},
        ])
        first_requests.append({"entry": entry, "request_sha256": runner.sha(canonical(payload))})
    write(assets / "WP6-FIRST-REQUEST-HASHES.json", {"freeze_sha256": digest, "requests": first_requests})
    return {"status": "VALIDATED_DRY_RUN", "freeze_sha256": digest, "slots": len(first_requests), "http_requests": 0}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("h1", "core", "h3-replay", "probe", "output"):
        parser.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    parser.add_argument("--runner-commit", required=True)
    print(json.dumps(create(parser.parse_args())))
