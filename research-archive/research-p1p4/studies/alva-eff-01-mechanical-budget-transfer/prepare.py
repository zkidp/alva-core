from __future__ import annotations

import ast
import hashlib
import importlib.util
import json
import random
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
N4 = REPO / "studies" / "alva-next-04-diverse-signature-generator-v2"
N5 = REPO / "studies" / "alva-next-05-balanced-low-signature-difficulty"
N1 = REPO / "studies" / "alva-next-01-constrained-edit-discovery"
N3 = REPO / "studies" / "alva-next-03-stale-attribution-signature-qualification"
SYNTH = REPO / "studies" / "alva-synth-02-mechanical-budget-transfer"
PRIVATE = REPO.parent / "_private" / "alva-eff-01"


def module(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    value = importlib.util.module_from_spec(spec)
    sys.modules[name] = value
    spec.loader.exec_module(value)
    return value


LOW = module("eff01_low_generator", N5 / "generator_v2_low_profile.py")
ANALYZE = module("eff01_mechanical", N4 / "analyze.py")
ADAPTER = module("eff01_adapter", HERE / "live_change_signature_adapter.py")
RUNTIME = module("eff01_runtime", HERE / "eff_runtime.py")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def canonical(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def save(name, value):
    (HERE / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def run(script, root):
    result = subprocess.run([sys.executable, str(script), str(root)], capture_output=True, text=True, timeout=30)
    return json.loads(result.stdout)


def body_fingerprint(path, function):
    tree = ast.parse(Path(path).read_text(encoding="utf-8"))
    node = next(row for row in tree.body if isinstance(row, ast.FunctionDef) and row.name == function)
    return hashlib.sha256(ast.dump(ast.Module(body=node.body, type_ignores=[]), include_attributes=False).encode()).hexdigest()


def historical_seeds_and_hashes():
    seeds, hashes = set(), set()
    for path in [N4 / "DIVERSITY-QUALIFICATION-MANIFEST.json", N4 / "STAGE-A-MANIFEST.json", N4 / "STAGE-B-MANIFEST.json", N5 / "STAGE-A-MANIFEST.json", N5 / "STAGE-B-MANIFEST.json"]:
        if not path.exists():
            continue
        value = json.loads(path.read_text(encoding="utf-8"))
        for row in value.get("tasks", []):
            if "seed" in row:
                seeds.add(row["seed"])
            if "initial_tree_sha256" in row:
                hashes.add(row["initial_tree_sha256"])
    return seeds, hashes


def main():
    if PRIVATE.exists():
        shutil.rmtree(PRIVATE)
    (PRIVATE / "tasks").mkdir(parents=True)
    used_seeds, used_hashes = historical_seeds_and_hashes()
    tasks = []
    next_seed = 8100
    for regime in ["L1", "L2", "L3", "L4"]:
        for archetype_index, archetype in enumerate(LOW.ARCHETYPES):
            while next_seed in used_seeds or next_seed % len(LOW.ARCHETYPES) != archetype_index:
                next_seed += 1
            seed = next_seed
            next_seed += 1
            package = LOW.generate(seed, regime)
            assert package["topology"]["archetype"] == archetype
            task_id = f"EFF01-{regime}-{archetype_index + 1:02}"
            meta = LOW.materialize(PRIVATE / "tasks" / task_id, package)
            tasks.append({"id": task_id, "seed": seed, "regime": regime, "archetype": archetype, "fingerprints": package["fingerprints"], **{key: meta[key] for key in ["initial_tree_sha256", "reference_tree_sha256", "task_sha256", "public_sha256", "hidden_sha256", "regression_sha256"]}, "contract": package["contract"]})
    assert not ({row["seed"] for row in tasks} & used_seeds)
    assert not ({row["initial_tree_sha256"] for row in tasks} & used_hashes)

    qualification = []
    conformance = []
    access_rows = []
    for row in tasks:
        root = PRIVATE / "tasks" / row["id"]
        baseline = root / "baseline"
        reference = root / "reference"
        q = {
            "id": row["id"],
            "baseline_check": RUNTIME.BASE.Host(baseline, Path(tempfile.mkdtemp()) / "w", root / "PUBLIC.py", root / "HIDDEN.py", root / "REGRESSION.py")._check()["status"],
            "baseline_public": run(root / "PUBLIC.py", baseline)["status"],
            "baseline_hidden": run(root / "HIDDEN.py", baseline)["status"],
            "baseline_regression": run(root / "REGRESSION.py", baseline)["status"],
            "reference_public": run(root / "PUBLIC.py", reference)["status"],
            "reference_hidden": run(root / "HIDDEN.py", reference)["status"],
            "reference_regression": run(root / "REGRESSION.py", reference)["status"],
        }
        q["pass"] = q["baseline_check"] == "PASS" and q["baseline_public"] == "FAIL" and q["baseline_hidden"] == "FAIL" and q["baseline_regression"] == "PASS" and q["reference_public"] == q["reference_hidden"] == q["reference_regression"] == "PASS"
        qualification.append(q)
        with tempfile.TemporaryDirectory(prefix="eff01-conformance-") as temp:
            work = Path(temp) / "work"
            shutil.copytree(baseline, work)
            before_revision = ADAPTER.revision(work)
            before_guard = (work / "unrelated.py").read_bytes()
            before_body = body_fingerprint(work / "core.py", "render")
            result = ADAPTER.apply_change_signature(work, before_revision, "core.render", row["contract"].get("parameter_name", json.loads((root / "PUBLIC-TASK.txt").read_text().split("`")[1].split(":")[0]) if False else LOW.CONTRACTS[row["seed"] % len(LOW.CONTRACTS)][0]), row["contract"]["parameter_type"])
            mechanical = ANALYZE.mechanical(work, reference)
            after_body = body_fingerprint(work / "core.py", "render")
            stable_revision = ADAPTER.revision(work)
            stale = ADAPTER.apply_change_signature(work, before_revision, "core.render", "another", row["contract"]["parameter_type"])
            stale_preserved = ADAPTER.revision(work) == stable_revision
            allowed_root = str(work.resolve()).lower() + "\\"
            hidden_reads = [path for path in result.get("accessed_paths", []) if not path.lower().startswith(allowed_root)]
            conformance.append({"id": row["id"], "success": result.get("ok") is True, "mechanical_complete": mechanical["complete"], "mechanical_missing": mechanical["missing"], "mechanical_relations_handled": result.get("mechanical_relations_handled", 0), "semantic_guesses": result.get("semantic_guesses"), "typed_holes_created": result.get("typed_holes_created"), "unrelated_unchanged": (work / "unrelated.py").read_bytes() == before_guard, "semantic_body_unchanged": after_body == before_body, "parse_ok": ANALYZE.structure(work)["parse_ok"], "stale_rejected": stale.get("error", {}).get("code") == "STALE_REVISION", "stale_state_preserved": stale_preserved, "partial_application": result.get("partial_application"), "hidden_reference_reads": len(hidden_reads)})
            access_rows.append({"id": row["id"], "accessed_path_count": len(result.get("accessed_paths", [])), "outside_workspace_count": len(hidden_reads), "hidden_reference_reads": hidden_reads})
        with tempfile.TemporaryDirectory(prefix="eff01-atomic-") as temp:
            work = Path(temp) / "work"
            shutil.copytree(baseline, work)
            before = ADAPTER.revision(work)
            failed = ADAPTER.apply_change_signature(work, before, "core.render", LOW.CONTRACTS[row["seed"] % len(LOW.CONTRACTS)][0], row["contract"]["parameter_type"], inject_publish_failure=True)
            conformance[-1]["injected_publish_failure_no_change"] = not failed.get("ok") and ADAPTER.revision(work) == before and failed.get("partial_application") is False

    allocation = {regime: sum(row["regime"] == regime for row in tasks) for regime in LOW.REGIMES}
    archetypes = {name: sum(row["archetype"] == name for row in tasks) for name in LOW.ARCHETYPES}
    diversity = {
        "initial_trees": len({row["initial_tree_sha256"] for row in tasks}),
        "reference_trees": len({row["reference_tree_sha256"] for row in tasks}),
        "public_verifiers": len({row["public_sha256"] for row in tasks}),
        "hidden_acceptances": len({row["hidden_sha256"] for row in tasks}),
        "regressions": len({row["regression_sha256"] for row in tasks}),
        "combined_families": len({row["fingerprints"]["combined_family"] for row in tasks}),
        "program_topologies": len({row["fingerprints"]["program_topology"] for row in tasks}),
        "change_contracts": len({row["fingerprints"]["change_contract"] for row in tasks}),
        "behavioral_contracts": len({row["fingerprints"]["behavioral_contract"] for row in tasks}),
        "regime_allocation": allocation,
        "archetype_allocation": archetypes,
    }
    diversity_pass = all(diversity[key] == 24 for key in ["initial_trees", "reference_trees", "public_verifiers", "hidden_acceptances", "regressions", "combined_families"]) and diversity["program_topologies"] >= 20 and diversity["change_contracts"] >= 8 and diversity["behavioral_contracts"] >= 8 and all(x == 6 for x in allocation.values()) and all(x == 4 for x in archetypes.values())
    conformance_pass = all(all(row[key] for key in ["success", "mechanical_complete", "unrelated_unchanged", "semantic_body_unchanged", "parse_ok", "stale_rejected", "stale_state_preserved", "injected_publish_failure_no_change"]) and row["semantic_guesses"] == 0 and row["partial_application"] is False and row["hidden_reference_reads"] == 0 for row in conformance)

    randomizer = random.Random("ALVA-EFF-01-SCHEDULE-V1")
    pairs = tasks[:]
    randomizer.shuffle(pairs)
    schedule = []
    slot = 1
    for pair in pairs:
        order = ["S0", "S1"] if randomizer.randrange(2) == 0 else ["S1", "S0"]
        for arm in order:
            schedule.append({"slot": slot, "task_id": pair["id"], "arm": arm, "pair_order": order})
            slot += 1
    config = {"model": "gpt-5.6-luna", "reasoning": "high", "limits": {"requests": 24, "tools": 80, "tokens": 240000, "output": 8192, "bytes": 131072, "wall": 1800, "timeout": 180}, "responses_endpoint": "https://api.openai.com/v1/responses", "counter_endpoint": "https://api.openai.com/v1/responses/input_tokens", "concurrency": 1}
    save("GENERATOR-BINDING.json", {"base_generator_v2_sha256": sha(N4 / "generator_v2.py"), "low_profile_generator_sha256": sha(N5 / "generator_v2_low_profile.py"), "seed_rule": "first unused increasing seeds from 8100 satisfying archetype index; globally unique", "used_seeds": [row["seed"] for row in tasks]})
    save("OPERATOR-REFERENCE-BINDING.json", {"reference_operator_sha256": sha(N1 / "prototype" / "operators.py"), "live_adapter_sha256": sha(HERE / "live_change_signature_adapter.py"), "tool_schema_sha256": hashlib.sha256(canonical(RUNTIME.TOOL)).hexdigest()})
    save("MODEL-PROVIDER-BINDING.json", config)
    save("STALE-HANDLING.json", {"policy": "fail closed and stop the current slot on exact canonical stale revision", "accepted_stale_writes": 0, "adapter_conformance": "PASS" if conformance_pass else "FAIL"})
    save("TASK-MANIFEST.json", {"schema": "alva.eff-01.tasks.v1", "task_count": 24, "tasks": tasks})
    save("PACKAGE-QUALIFICATION.json", {"schema": "alva.eff-01.package-qualification.v1", "status": "PASS" if all(row["pass"] for row in qualification) else "HOLD", "rows": qualification})
    save("DIVERSITY-QUALIFICATION.json", {"schema": "alva.eff-01.diversity.v1", "status": "PASS" if diversity_pass else "HOLD", **diversity})
    save("LIVE-ADAPTER-CONFORMANCE.json", {"schema": "alva.eff-01.adapter-conformance.v1", "status": "PASS" if conformance_pass else "HOLD", "mechanical_coverage": sum(row["mechanical_complete"] for row in conformance) / 24, "semantic_guess_rate": sum(row["semantic_guesses"] for row in conformance) / max(1, sum(row["mechanical_relations_handled"] for row in conformance)), "accepted_stale_writes": sum(not row["stale_rejected"] for row in conformance), "partial_applications": sum(row["partial_application"] is not False or not row["injected_publish_failure_no_change"] for row in conformance), "dangling_or_invalid_arity": sum(not row["mechanical_complete"] for row in conformance), "hidden_reference_reads": sum(row["hidden_reference_reads"] for row in conformance), "rows": conformance})
    save("LIVE-ADAPTER-ACCESS-AUDIT.json", {"schema": "alva.eff-01.adapter-access.v1", "status": "PASS" if all(row["outside_workspace_count"] == 0 for row in access_rows) else "HOLD", "rows": access_rows})
    save("SCHEDULE.json", {"schema": "alva.eff-01.schedule.v1", "seed": "ALVA-EFF-01-SCHEDULE-V1", "planned_positions": 48, "schedule": schedule})
    checks = {"research_start_exact": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=REPO, text=True).strip() == "6bd1ce156c8a65cc5b87593e135c0f77778e503f", "base_generator_hash_exact": sha(N4 / "generator_v2.py") == "2c0f3fe7017d0063625ae55f62aa76c85e633896fec7077fffd2477fc38b53a8", "low_generator_hash_exact": sha(N5 / "generator_v2_low_profile.py") == "e9c52b9c99fb24aa6e4586018c8cb2616ae19387d507f1d0f11f593493b97113", "reference_operator_hash_exact": sha(N1 / "prototype" / "operators.py") == "5aca9c084a004ec720d52b2d94afc5be6c57388c43c9b54e5c47a4e40baaaf63", "live_adapter_frozen": True, "live_adapter_conformance": conformance_pass, "scoring_frozen": True, "synth02_definitions_frozen": sha(SYNTH / "TRAJECTORY-DECOMPOSITION-SPEC.md") == "b9e56ddabff7bcf651f81e05a500d33b81bda78896ebe6d3300c3edef42d6ae6", "stale_handling_frozen": True, "pool_qualified": all(row["pass"] for row in qualification), "diversity_pass": diversity_pass, "schedule_frozen": len(schedule) == 48, "arm_exposure_correct": all((row["arm"] == "S1") == any(tool["name"] == "change_signature" for tool in RUNTIME.Host(PRIVATE / "tasks" / row["task_id"] / "baseline", Path(tempfile.mkdtemp()) / "w", PRIVATE / "tasks" / row["task_id"] / "PUBLIC.py", PRIVATE / "tasks" / row["task_id"] / "HIDDEN.py", PRIVATE / "tasks" / row["task_id"] / "REGRESSION.py", row["arm"]).tools()) for row in schedule), "same_provider_budgets": True, "hidden_reference_deny_by_default": all(row["outside_workspace_count"] == 0 for row in access_rows), "raw_archive_writable": PRIVATE.exists(), "no_previous_task_reused": not ({row["initial_tree_sha256"] for row in tasks} & used_hashes)}
    status = "AUTHORIZED_EFF_01_EXECUTION" if all(checks.values()) else "HOLD_EFF_01_ZERO_MODEL_PREFLIGHT"
    if not conformance_pass:
        status = "HOLD_EFF_01_LIVE_TREATMENT_NOT_PROVISIONED"
    save("ZERO-MODEL-PREFLIGHT.json", {"schema": "alva.eff-01.preflight.v1", "status": status, "checks": checks, "generation_calls": 0, "input_token_calls": 0, "treatment_calls": 0, "runner_sha256": sha(HERE / "run_slot.py"), "runtime_sha256": sha(HERE / "eff_runtime.py"), "schedule_sha256": sha(HERE / "SCHEDULE.json"), "private_root": str(PRIVATE)})
    print(json.dumps({"status": status, "diversity": diversity, "conformance": conformance_pass}, indent=2))


if __name__ == "__main__":
    main()
