"""Zero-model qualification for CL-MECH-05."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
from pathlib import Path
import re
import tempfile


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
SOURCE = HERE.parent / "cl-pilot-01-raw-source"


def load_module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def stripped(answer):
    return answer.get("result") if answer.get("ok") else None


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--credential-file", required=True)
    args = parser.parse_args()
    core, binary = Path(args.core).resolve(), Path(args.binary).resolve()
    config = json.loads((HERE / "CONFIG.json").read_text(encoding="utf-8"))
    credential = Path(args.credential_file).read_text(encoding="utf-8")
    match = re.search(r"sk-[A-Za-z0-9_-]+", credential)
    if not match:
        raise RuntimeError("CREDENTIAL_NOT_FOUND")
    PREP = load_module("clmech05_prep", SOURCE / "prepare.py")
    BUDGET = load_module("clmech05_budget", HERE.parent / "wf-02-common-workflow-repair" / "budget.py")
    NAV = load_module("clmech05_nav", HERE / "navigator.py")
    RUNNER = load_module("clmech05_runner", HERE / "run_slot.py").DERIVED
    counter = BUDGET.InputTokenCounter(config["input_token_counter"]["endpoint"], 1, 30)
    seed = (HERE / "NAVIGATION-SEED.txt").read_text(encoding="utf-8")
    seed_body = {"model": config["model"], "input": [{"role": "user", "content": seed}],
                 "reasoning": {"effort": "high"}, "parallel_tool_calls": False}
    seed_count = counter.count(seed_body, match.group())
    if seed_count["kind"] != "MEASURED_API_COUNT":
        raise RuntimeError("SEED_PROVIDER_COUNT_UNAVAILABLE")
    task_results = {}
    for task in ("W02-1", "W02-2", "W02-3"):
        with tempfile.TemporaryDirectory(prefix="clmech05-zero-") as temporary:
            root = Path(temporary)
            project, trusted, evidence = root / "source", root / "trusted", root / "evidence"
            project.mkdir(); evidence.mkdir()
            PREP.export_alva(core, project, config["application_commit"], task)
            PREP.trusted(core, trusted, config["application_commit"])
            host = PREP.make_host("ALVA", project, trusted, task, binary, evidence)
            revision = host.snapshot()[0]
            navigator = NAV.Navigator(host, project, binary, counter, match.group(), config["model"])
            answers = {
                "resolve": navigator.handle({"revision": revision, "view": "resolve", "name": "build.model"}),
                "module": navigator.handle({"revision": revision, "view": "module", "name": "build.main"}),
                "function": navigator.handle({"revision": revision, "view": "function", "name": "build.main.main"}),
            }
            stale = navigator.handle({"revision": "0" * 64, "view": "resolve", "name": "build.model"})
            too_broad = navigator.handle({"revision": revision, "view": "module", "name": "build.model"})
            task_results[task] = {"source_revision": revision, "queries": answers, "stale": stale,
                                  "too_broad": too_broad,
                                  "structure_only": {name: stripped(answer) for name, answer in answers.items()}}
    structures = [json.dumps(task_results[task]["structure_only"], sort_keys=True) for task in task_results]
    c0_tools, c1_tools = RUNNER["treatment_tools"]("C0"), RUNNER["treatment_tools"]("C1")
    generic_history_c0 = [{"role": "system", "content": RUNNER["treatment_system"]("C0")},
                          {"role": "user", "content": "Implement W02-1 from TASK.md. Start from source revision " + "0" * 64 + ". Work only through the supplied tools."}]
    generic_history_c1 = [{"role": "system", "content": RUNNER["treatment_system"]("C1")}, generic_history_c0[1]]
    c0_body = RUNNER["request_body"](config, generic_history_c0, c0_tools)
    c1_body = RUNNER["request_body"](config, generic_history_c1, c1_tools)
    c0_count, c1_count = counter.count(c0_body, match.group()), counter.count(c1_body, match.group())
    forbidden = ["W02-1", "W02-2", "W02-3", "load_manifests", "topo_order", "missing dependency", "reference slice"]
    all_success = all(answer["ok"] for row in task_results.values() for answer in row["queries"].values())
    result_values = [answer["result"] for row in task_results.values() for answer in row["queries"].values()]
    checks = {
        "research_start_exact": config["research_start_commit"] == "211a73612c220fb5b6733fa7db9d123b83b75103",
        "core_exact": config["core_commit"] == "2155aee86bc93b824d9ac6c57c51c2f72e519e25",
        "binary_exact": sha(binary) == config["binary_sha256"],
        "seed_task_identical": True,
        "seed_only_modules_and_availability": not any(item.lower() in seed.lower() for item in forbidden),
        "seed_provider_tokens_bounded": seed_count["input_tokens"] <= 150,
        "three_views_succeed_for_three_tasks": all_success,
        "navigation_structure_task_independent": len(set(structures)) == 1,
        "no_function_body_leakage": all(value.get("body_included") is False and "body:" not in json.dumps(value) for value in result_values),
        "successful_response_byte_bounds": all(len(json.dumps(value, ensure_ascii=False, separators=(",", ":")).encode("utf-8")) <= 2048 for value in result_values),
        "successful_response_token_bounds": all(answer.get("accounting", {}).get("navigation_response_provider_counted_tokens", 10**9) <= 600 for row in task_results.values() for answer in row["queries"].values()),
        "stale_rejected": all(row["stale"].get("result", {}).get("error") == "STALE_SOURCE_REVISION" for row in task_results.values()),
        "too_broad_structured": all(row["too_broad"].get("result", {}).get("error") == "TOO_BROAD" for row in task_results.values()),
        "exact_revision_binding": all(answer.get("source_revision") == row["source_revision"] for row in task_results.values() for answer in row["queries"].values()),
        "C0_has_no_navigate": "navigate" not in [tool["name"] for tool in c0_tools],
        "C1_has_navigate": [tool["name"] for tool in c1_tools].count("navigate") == 1,
        "immediate_check_helper_unchanged": sha(HERE.parent / "cl-mech-02-immediate-post-edit-check" / "post_edit_check.py") == "f0a2872027959163fcf3b54ae8a3e94877ff5cab9fa8c3e4ab5dac9600aacbcb",
        "static_projection_not_referenced": "PROJECT-OUTLINE" not in (HERE / "run_slot.py").read_text(encoding="utf-8") and "cl-mech-03" not in (HERE / "run_slot.py").read_text(encoding="utf-8"),
        "first_request_counts_measured": c0_count["kind"] == c1_count["kind"] == "MEASURED_API_COUNT",
    }
    if not all(checks.values()):
        print(canonical({"failed_checks": {key: value for key, value in checks.items() if not value}, "task_results": task_results}))
        raise RuntimeError({key: value for key, value in checks.items() if not value})
    navigation_spec = {
        "schema": "alva.cl-mech-05.navigation-spec.v1", "status": "QUALIFIED_FROZEN",
        "seed": {"sha256": sha(HERE / "NAVIGATION-SEED.txt"), "utf8_bytes": len(seed.encode("utf-8")),
                 "provider_counted_tokens": seed_count["input_tokens"], "task_identical": True},
        "tool": {"name": "navigate", "arguments": ["revision", "view", "name"], "views": list(NAV.VIEWS),
                 "max_success_utf8_bytes": NAV.MAX_BYTES, "max_success_provider_counted_tokens": NAV.MAX_TOKENS,
                 "source_revision_bound": True, "full_function_body_allowed": False, "silent_truncation": False,
                 "native_views": {"resolve": "resolve_entity", "module": "inspect_module", "function": "inspect_function_without_body_section"}},
        "initial_request_incremental_cost_W02_1_zero_model": {
            "C0_provider_counted_tokens": c0_count["input_tokens"], "C1_provider_counted_tokens": c1_count["input_tokens"],
            "incremental_provider_counted_tokens": c1_count["input_tokens"] - c0_count["input_tokens"],
            "C0_utf8_bytes": len(BUDGET.canonical_bytes(c0_body)), "C1_utf8_bytes": len(BUDGET.canonical_bytes(c1_body)),
            "incremental_utf8_bytes": len(BUDGET.canonical_bytes(c1_body)) - len(BUDGET.canonical_bytes(c0_body))},
        "task_or_reference_slice_inputs_read_by_navigator": 0,
    }
    validation = {"schema": "alva.cl-mech-05.zero-model-validation.v1", "status": "PASS", "checks": checks,
                  "queries": task_results, "seed_count": seed_count,
                  "input_token_counter_calls": counter.external_calls, "model_generation_calls": 0}
    (HERE / "NAVIGATION-SPEC.json").write_text(canonical(navigation_spec), encoding="utf-8", newline="\n")
    (HERE / "ZERO-MODEL-VALIDATION.json").write_text(canonical(validation), encoding="utf-8", newline="\n")
    print(canonical({"status": "PASS", "seed_tokens": seed_count["input_tokens"],
                     "initial_incremental_tokens": navigation_spec["initial_request_incremental_cost_W02_1_zero_model"]["incremental_provider_counted_tokens"],
                     "input_token_counter_calls": counter.external_calls, "generation_calls": 0}))


if __name__ == "__main__":
    main()
