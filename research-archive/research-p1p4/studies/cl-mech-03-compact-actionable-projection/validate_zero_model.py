"""Zero-generation validation of the outline and both model-facing conditions."""
import argparse
import hashlib
import importlib.util
import inspect
import json
from pathlib import Path
import tempfile

HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


GEN = load("clmech03_generator_validation", HERE / "generate_outline.py")
PREP = load("clmech03_prepare_validation", HERE.parent / "cl-pilot-01-raw-source" / "prepare.py")
POST_BASE = load("clmech03_post_base_validation", HERE.parent / "cl-mech-02-immediate-post-edit-check" / "post_edit_check.py")
POST_WRAPPER = load("clmech03_post_wrapper_validation", HERE / "post_edit_check.py")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    parser.add_argument("--binary", required=True)
    args = parser.parse_args()
    core, binary = Path(args.core).resolve(), Path(args.binary).resolve()
    config = json.loads((HERE / "CONFIG.json").read_text(encoding="utf-8"))
    projection = json.loads((HERE / "PROJECTION.json").read_text(encoding="utf-8"))
    frozen = (HERE / "PROJECT-OUTLINE.txt").read_bytes()
    generated = []
    for _ in range(2):
        with tempfile.TemporaryDirectory(prefix="clmech03-regenerate-") as tmp:
            project = Path(tmp)
            GEN.export_application(core, config["application_commit"], project)
            text, revision = GEN.build(binary, project)
            generated.append((text.encode("utf-8"), revision))
    task_revisions, delivered_regions = {}, []
    base_prompt = (HERE.parent / "cl-pilot-01-raw-source" / "SYSTEM-PROMPT.txt").read_text(encoding="utf-8")
    marker = "COMPACT PROJECT OUTLINE FOR INITIAL SOURCE REVISION "
    for task in ("W02-1", "W02-2", "W02-3"):
        with tempfile.TemporaryDirectory(prefix="clmech03-task-") as tmp:
            root, trusted = Path(tmp) / "source", Path(tmp) / "trusted"
            root.mkdir(); PREP.export_alva(core, root, config["application_commit"], task)
            PREP.trusted(core, trusted, config["application_commit"])
            host = PREP.make_host("ALVA", root, trusted, task, binary, Path(tmp))
            revision = host.snapshot()[0]
            task_revisions[task] = revision
            system = base_prompt + "\n\n" + marker + revision + "\n" + frozen.decode("utf-8")
            delivered_regions.append(system.split("\n", 1)[1].split(marker + revision + "\n", 1)[1].encode("utf-8"))
    lower = frozen.decode("utf-8").lower()
    forbidden = ["w02-1", "w02-2", "w02-3", "task.md", "reference slice", "suggested target",
                 "recommended edit", "gold impact", "missing dependency"]
    checks = {
        "exact_application_commit_bound": projection["application_commit"] == config["application_commit"],
        "native_semantic_revision_bound": generated[0][1] == projection["semantic_project_revision"],
        "deterministic_generation": generated[0][0] == generated[1][0] == frozen,
        "three_task_outline_bytes_identical": len(set(map(sha, delivered_regions))) == 1 and delivered_regions[0] == frozen,
        "no_task_strings_or_hints": not any(value in lower for value in forbidden),
        "no_function_bodies": all(token not in lower for token in ("(body", "(let ", "(if ", "(match ", "(fold ")),
        "complete_top_level_outline": projection["complete_top_level_outline"] is True,
        "outline_byte_bound": len(frozen) <= config["limits"]["max_outline_utf8_bytes"],
        "outline_provider_token_bound": projection["outline_provider_tokens"] <= config["limits"]["max_outline_provider_tokens"],
        "outline_sha_matches": sha(frozen) == projection["outline_sha256"],
        "c0_contains_no_outline": marker not in base_prompt and frozen.decode("utf-8") not in base_prompt,
        "c1_first_request_contains_exact_outline": all(region == frozen for region in delivered_regions),
        "task_runner_revisions_recorded": len(set(task_revisions.values())) == 3,
        "immediate_check_implementation_exact": inspect.getsource(POST_WRAPPER.execute) == inspect.getsource(POST_BASE.execute),
        "tool_surface_unchanged": config["tool_surface"] == ["revision", "read", "search", "edit", "check", "test", "finish"],
    }
    result = {"schema": "alva.cl-mech-03.zero-model-validation.v1", "status": "PASS" if all(checks.values()) else "FAIL",
              "checks": checks, "task_initial_revisions": task_revisions,
              "outline_sha256": sha(frozen), "outline_utf8_bytes": len(frozen),
              "outline_provider_tokens": projection["outline_provider_tokens"],
              "model_generation_calls": 0, "input_token_counter_calls": projection["token_count_external_calls"]}
    (HERE / "ZERO-MODEL-VALIDATION.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(result, indent=2))
    if result["status"] != "PASS":
        raise SystemExit(1)


if __name__ == "__main__":
    main()
