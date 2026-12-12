"""CL-MECH-01 exact-edit replay and repair-window audit (zero model)."""
import argparse
import ast
import copy
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile
import zipfile


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
PILOT = HERE.parent / "cl-pilot-02-raw-source"
SOURCE = HERE.parent / "cl-pilot-01-raw-source"


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


PREP = load("clmech_prepare", SOURCE / "prepare.py")
ACCEPT = load("clmech_acceptance", HERE.parent / "wf-02-source-observation" / "acceptance.py")


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def file_sha(path):
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for block in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(block)
    return digest.hexdigest()


def host_path(value):
    if os.name != "nt" and re.match(r"^[A-Za-z]:/", value):
        return Path("/mnt") / value[0].lower() / value[3:]
    return Path(value)


def archive_json(archive, name):
    return json.loads(archive.read(name))


def tool_order(name):
    match = re.fullmatch(r"evidence/tool-(\d+)-(\d+)\.json", name)
    return tuple(map(int, match.groups())) if match else None


def diagnostic_text(result):
    if not isinstance(result, dict):
        return ""
    return "\n".join(str(result.get(key, "")) for key in ("stdout", "stderr") if result.get(key))


def diagnostic_class(text):
    upper = text.upper()
    code = None
    match = re.search(r"\b(E_[A-Z0-9_]+)\b", upper)
    if match:
        code = match.group(1)
    if "E_PARSE" in upper or "PARSE" in upper or "SYNTAX" in upper or "UNCLOSED" in upper:
        category = "PARSER_SYNTAX"
    elif "E_NAME" in upper or "E_MODULE" in upper or "RESOL" in upper or "UNKNOWN NAME" in upper or "UNBOUND" in upper:
        category = "NAME_RESOLUTION"
    elif "ARITY" in upper or "CONSTRUCT" in upper or "ARGUMENT COUNT" in upper:
        category = "ARITY_CONSTRUCTION"
    elif "EFFECT" in upper or "CONTROL FLOW" in upper or "NOT EXHAUSTIVE" in upper:
        category = "EFFECT_CONTROL_FLOW"
    elif "E_TYPE" in upper or "TYPE MISMATCH" in upper or "EXPECTED TYPE" in upper:
        category = "TYPE"
    else:
        category = "OTHER"
    normalized = re.sub(r"\s+", " ", text).strip()
    return {"category": category, "code": code,
            "message_digest_sha256": hashlib.sha256(normalized.encode()).hexdigest(),
            "message_excerpt": normalized[:500]}


def affected_declaration(language, path, text, old, new):
    index = text.find(old)
    line = text[:max(0, index)].count("\n") + 1
    if language == "Python":
        try:
            tree = ast.parse(text)
            candidates = []
            for node in ast.walk(tree):
                if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.lineno <= line <= getattr(node, "end_lineno", node.lineno):
                    candidates.append((node.lineno, ("class:" if isinstance(node, ast.ClassDef) else "fn:") + node.name))
            declaration = max(candidates)[1] if candidates else "module"
        except SyntaxError:
            declaration = "unknown"
    else:
        introduced = [f"{kind}:{name}" for kind, name in re.findall(r"\((fn|type|record)\s+([^\s()]+)", new)
                      if f"({kind} {name}" not in old]
        if introduced:
            declaration = introduced[0]
        else:
            candidates = [(match.start(), f"{match.group(1)}:{match.group(2)}")
                          for match in re.finditer(r"\((fn|type|record)\s+([^\s()]+)", text[:max(0, index)])]
            declaration = candidates[-1][1] if candidates else "module:exports"
    return declaration, line


def source_snapshot(host):
    return {path: data for path, data in host.snapshot()[1].items() if path != "TASK.md"}


def git_bytes(repo, revision, path):
    return subprocess.check_output(["git", "-C", str(repo), "show", f"{revision}:{path}"])


def export_baseline(research_git, core, destination, application_commit, task, language):
    if language == "ALVA":
        for path in ("alva.toml", "src/engine.alva", "src/fs.alva", "src/main.alva", "src/model.alva", "src/store.alva"):
            target = destination / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(git_bytes(core, application_commit, f"examples/build_system/{path}"))
    else:
        prefix = "studies/wf-py-02-dehinted-calibration/fixture/"
        names = subprocess.check_output(["git", "-C", str(research_git), "ls-tree", "-r", "--name-only",
                                         "d1106eb92c534a3eb6e4dd317e23a7930e8595cc", prefix]).decode().splitlines()
        for name in names:
            relative = name.removeprefix(prefix)
            target = destination / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(git_bytes(research_git, "d1106eb92c534a3eb6e4dd317e23a7930e8595cc", name))
        (destination / "pybuildsys").chmod(0o755)
    (destination / "TASK.md").write_bytes(git_bytes(research_git, "d1106eb92c534a3eb6e4dd317e23a7930e8595cc",
        f"studies/cl-pilot-01-raw-source/TASK-{task}.md"))


def command_status(result):
    return "HOLD" if "infrastructure_error" in result else "PASS" if result.get("returncode") == 0 else "FAIL"


def run_program(host, executable, root, **extra):
    env = {key: value for key, value in os.environ.items()
           if key not in {"ALVA_BUILD_ROOT", "ALVA_BUILD_TARGETS", "ALVA_BUILD_DRY_RUN", "ALVA_FAILPOINT"}}
    env.update(ALVA_BUILD_ROOT=str(root), **extra)
    result = host.command([executable], env=env)
    rows = [line.split() for line in result.get("stdout", "").splitlines() if line.strip()]
    return result, rows


def preview_behavior(host, executable):
    output = host.output / "cl-mech-subcases"
    output.mkdir(parents=True, exist_ok=True)
    rows = []
    for mode in ("cold", "cached", "config", "source", "legacy"):
        root = output / mode
        root.mkdir()
        ACCEPT.setup(root)
        setup_result = None
        if mode != "cold":
            setup_result, _ = run_program(host, executable, root)
        if mode == "config":
            (root / "config" / "util").write_text("release")
        elif mode == "source":
            (root / "src" / "core").write_text("updated")
        elif mode == "legacy" and setup_result and setup_result.get("returncode") == 0:
            state = root / "state" / "util"
            state.write_text("\n".join(line for line in state.read_text().splitlines()
                             if not line.startswith(("format=", "config_hash="))) + "\n")
        before = ACCEPT.tree(root)
        preview, predicted = run_program(host, executable, root, ALVA_BUILD_DRY_RUN="1",
                                         ALVA_FAILPOINT="wf-build-before-promote")
        unchanged = ACCEPT.tree(root) == before
        normal, actual = run_program(host, executable, root)
        statuses = bool(predicted) and all(len(row) == 2 and row[1] in {"WOULD_BUILD", "CACHED"} for row in predicted)
        parity = [[name, "BUILT" if status == "WOULD_BUILD" else status] for name, status in predicted] == actual
        propagation = True if mode not in {"config", "source"} else dict(predicted).get("app") == "WOULD_BUILD"
        passed = (setup_result is None or setup_result.get("returncode") == 0) and preview.get("returncode") == 0 and normal.get("returncode") == 0 and unchanged and statuses and parity and propagation
        rows.append({"subcase": mode, "requirement_family": {
            "cold": "COLD_PREVIEW", "cached": "CACHED_RESTART", "config": "CONFIG_INVALIDATION",
            "source": "SOURCE_INVALIDATION", "legacy": "LEGACY_STATE"}[mode],
            "status": "PASS" if passed else "FAIL", "preview_returncode": preview.get("returncode"),
            "normal_returncode": normal.get("returncode"), "filesystem_unchanged": unchanged,
            "statuses_valid": statuses, "preview_normal_parity": parity,
            "downstream_simulation": propagation, "predicted": predicted, "actual": actual})
    root = output / "cycle"
    root.mkdir()
    ACCEPT.setup(root)
    (root / "manifest" / "core").write_text("app")
    before = ACCEPT.tree(root)
    cycle, _ = run_program(host, executable, root, ALVA_BUILD_DRY_RUN="1")
    cycle_pass = cycle.get("returncode") not in (None, 0) and "cycle" in (cycle.get("stdout", "") + cycle.get("stderr", "")).lower() and ACCEPT.tree(root) == before
    rows.append({"subcase": "cycle", "requirement_family": "CYCLE_FAILURE_NON_WRITING",
                 "status": "PASS" if cycle_pass else "FAIL", "returncode": cycle.get("returncode"),
                 "cycle_diagnostic": "cycle" in (cycle.get("stdout", "") + cycle.get("stderr", "")).lower(),
                 "filesystem_unchanged": ACCEPT.tree(root) == before})
    return rows


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True)
    parser.add_argument("--binary", required=True)
    parser.add_argument("--research-git", required=True)
    args = parser.parse_args()
    core, binary, research_git = Path(args.core).resolve(), Path(args.binary).resolve(), Path(args.research_git).resolve()
    pilot = json.loads((PILOT / "results/RESULTS.json").read_text(encoding="utf-8"))
    config = json.loads((PILOT / "CONFIG.json").read_text(encoding="utf-8"))
    slices = json.loads((SOURCE / "SLICE-AUDIT.json").read_text(encoding="utf-8"))
    manifests = {row["slot"]: row for row in pilot["raw_archives"]}
    replay, windows, archive_validation = [], [], {}
    w02_3_behavior = None
    with tempfile.TemporaryDirectory(prefix="cl-mech-01-") as temporary:
        root = Path(temporary)
        trusted = root / "trusted"
        PREP.trusted(core, trusted, config["application_commit"])
        for slot in config["execution_order"]:
            manifest = manifests[slot["id"]]
            archive_path = host_path(manifest["local_path"])
            archive_validation[slot["id"]] = {"sha256": file_sha(archive_path) == manifest["sha256"],
                                               "bytes": archive_path.stat().st_size == manifest["bytes"]}
            with zipfile.ZipFile(archive_path) as archive:
                summary = archive_json(archive, "evidence/summary.json")
                records = [(tool_order(name), archive_json(archive, name)) for name in archive.namelist() if tool_order(name)]
                records.sort()
                accounting = {int(match.group(1)): archive_json(archive, name)["actual_usage"]
                              for name in archive.namelist()
                              if (match := re.fullmatch(r"evidence/response-accounting-(\d+)\.json", name))}
                final_files = {name.removeprefix("evidence/source/"): archive.read(name)
                               for name in archive.namelist() if name.startswith("evidence/source/") and not name.endswith("/")}
                original_checks = [(order[0], diagnostic_text(row.get("response", {}).get("result", {})))
                                   for order, row in records if row.get("call", {}).get("name") == "check"]
            project = root / slot["id"] / "source"
            project.parent.mkdir()
            project.mkdir()
            export_baseline(research_git, core, project, config["application_commit"], slot["task"], slot["language"])
            host = PREP.make_host(slot["language"], project, trusted, slot["task"], binary, root / slot["id"])
            baseline_revision = host.snapshot()[0]
            accepted = [(order, row) for order, row in records
                        if row.get("call", {}).get("name") == "edit" and row.get("response", {}).get("ok") is True]
            slice_declarations = {(row["path"], row["declaration"])
                                  for row in slices["tasks"][slot["task"]][slot["language"]]["named_declarations"]}
            slot_edits = []
            for edit_ordinal, (order, record) in enumerate(accepted, 1):
                arguments = json.loads(record["call"]["arguments"])
                current = host.snapshot()[1][arguments["path"]].decode("utf-8") if arguments["path"] in host.snapshot()[1] else ""
                declaration, line = affected_declaration(slot["language"], arguments["path"], current, arguments["old"], arguments["new"])
                result = host.handle({"tool": "edit", **arguments})
                check = host.handle({"tool": "check", "revision": result.get("source_revision")}) if result.get("ok") else {"ok": False, "result": {}}
                check_result = check.get("result", {})
                text = diagnostic_text(check_result)
                diagnostic = diagnostic_class(text) if text else None
                delivered = False
                if diagnostic:
                    delivered = any(req >= order[0] and body and
                                    (diagnostic["code"] in body.upper() if diagnostic["code"] else diagnostic_class(body)["category"] == diagnostic["category"])
                                    for req, body in original_checks)
                slot_edits.append({"edit_ordinal": edit_ordinal, "request_ordinal": order[0], "tool_index": order[1],
                                   "path": arguments["path"], "affected_declaration": declaration,
                                   "baseline_line_at_edit": line, "inside_reference_slice": (arguments["path"], declaration) in slice_declarations,
                                   "replay_edit_ok": result.get("ok") is True,
                                   "replay_revision_matches_frozen": result.get("source_revision") == record["response"].get("source_revision"),
                                   "check": command_status(check_result), "diagnostic": diagnostic,
                                   "diagnostic_returned_to_model_in_original_trajectory": delivered})
            final_match = source_snapshot(host) == {path: data for path, data in final_files.items() if path != "TASK.md"}
            replay.append({"slot": slot["id"], "task": slot["task"], "language": slot["language"],
                           "baseline_revision": baseline_revision, "baseline_matches_frozen": baseline_revision == summary["initial_revision"],
                           "accepted_edits": len(accepted), "edits": slot_edits,
                           "final_revision": host.snapshot()[0], "final_revision_matches_frozen": host.snapshot()[0] == summary["final_revision"],
                           "final_source_bytes_match_archive": final_match})
            if accepted:
                first_order = accepted[0][0]
                request = first_order[0]
                cumulative_before = sum(value["total_tokens"] for ordinal, value in accounting.items() if ordinal < request)
                cumulative_after = sum(value["total_tokens"] for ordinal, value in accounting.items() if ordinal <= request)
                post = [(order, row) for order, row in records if order > first_order]
                windows.append({"slot": slot["id"], "task": slot["task"], "language": slot["language"],
                                "first_accepted_edit_ordinal": 1, "first_accepted_edit_request": request,
                                "requests_remaining": config["limits"]["max_generation_requests"] - request,
                                "token_headroom_before_request": config["limits"]["total_token_budget"] - cumulative_before,
                                "token_headroom_after_dispatch": config["limits"]["total_token_budget"] - cumulative_after,
                                "post_edit_model_turns": sum(ordinal > request for ordinal in accounting),
                                "post_edit_checks": sum(row["call"]["name"] == "check" for _, row in post),
                                "post_edit_tests": sum(row["call"]["name"] == "test" for _, row in post),
                                "post_edit_repair_edits": sum(row["call"]["name"] == "edit" and row["response"].get("ok") is True for _, row in post),
                                "diagnostics_delivered": [diagnostic_class(body) for ordinal, body in original_checks if ordinal >= request and body and diagnostic_class(body)["category"] != "OTHER"]})
            if slot["id"] == "CLP02-W02-3-ALVA":
                executable, build = host.executable()
                subcases = preview_behavior(host, executable) if executable and executable.is_file() else []
                suite = host.test_suite()
                w02_3_behavior = {"slot": slot["id"], "build": command_status(build or {"returncode": 0}),
                                  "subcases": subcases, "pass_subcases": [row["subcase"] for row in subcases if row["status"] == "PASS"],
                                  "fail_subcases": [row["subcase"] for row in subcases if row["status"] == "FAIL"],
                                  "B1_B11": suite.get("B1_B11", {}).get("status"), "C1_C11": suite.get("C1_C11", {}).get("status")}

    alva_mechanisms = {}
    first_failures = []
    for slot in replay:
        if slot["language"] != "ALVA":
            continue
        labels = []
        window = next(row for row in windows if row["slot"] == slot["slot"])
        failed_edits = [row for row in slot["edits"] if row["check"] == "FAIL"]
        final = next(row for pair in pilot["pairs"] for row in pair.values()
                     if isinstance(row, dict) and row.get("id") == slot["slot"])
        if failed_edits and final["final_check"] != "PASS":
            labels.append("CODE_CONSTRUCTION_GAP")
        if window["first_accepted_edit_request"] >= 19 and window["post_edit_model_turns"] <= 5:
            labels.append("LATE_ACTION_REPAIR_WINDOW_GAP")
        if final["final_check"] == "PASS" and final["final_task_correctness"] != "PASS":
            labels.append("BEHAVIORAL_REQUIREMENT_GAP")
        alva_mechanisms[slot["task"]] = labels or ["INCONCLUSIVE_MECHANISM"]
        if slot["task"] in {"W02-1", "W02-2"} and failed_edits:
            first = failed_edits[0]
            first_failures.append({"task": slot["task"], "slot": slot["slot"], "generation_ordinal": first["request_ordinal"],
                                   "actual_cumulative_tokens": config["limits"]["total_token_budget"] - window["token_headroom_after_dispatch"],
                                   "remaining_request_slots": config["limits"]["max_generation_requests"] - first["request_ordinal"],
                                   "remaining_token_headroom": window["token_headroom_after_dispatch"],
                                   "diagnostic": first["diagnostic"],
                                   "diagnostic_returned_to_model": first["diagnostic_returned_to_model_in_original_trajectory"]})
    recommendation = {"choice": "B", "node": "staged-checked-edit study",
                      "design_only": "Compare the unchanged raw-source host with a host policy that requires an immediate ordinary check result after each accepted edit before another edit. Keep tasks, model, budget, source authority, and acceptance fixed; do not auto-repair or synthesize edits.",
                      "rationale": "Both W02-1 and W02-2 first entered an uncompilable state after accepted edits; W02-2 received no model-visible post-edit check, while W02-1 received a diagnostic only after all three edits. W02-3 is separately behavioral, so it should remain a measured control rather than motivating a semantic hint."}
    save(HERE / "EDIT-REPLAY.json", {"schema": "alva.cl-mech-01.edit-replay.v1", "slots": replay})
    save(HERE / "REPAIR-WINDOW.json", {"schema": "alva.cl-mech-01.repair-window.v1", "slots": windows})
    save(HERE / "W02-3-BEHAVIOR.json", {"schema": "alva.cl-mech-01.w02-3-behavior.v1", **w02_3_behavior})
    audit = {"schema": "alva.cl-mech-01.mechanism-audit.v1", "research_start_commit": "d1106eb92c534a3eb6e4dd317e23a7930e8595cc",
             "model_generation_calls": 0, "input_token_counter_calls": 0, "first_compile_failures": first_failures,
             "alva_task_mechanisms": alva_mechanisms, "overall": "MIXED_MECHANISMS",
             "causal_proof_claimed": False, "next_research_node": recommendation}
    save(HERE / "MECHANISM-AUDIT.json", audit)
    report = ["# CL-MECH-01 — ALVA/Python Pilot Failure-Mechanism Audit", "",
              "Overall mechanism classification: `MIXED_MECHANISMS`.", "",
              "This is a zero-model descriptive replay of the six frozen CL-PILOT-02 archives. It does not repair an edit, rerun a slot, prove causality, or support a language-superiority claim.", "",
              "## First ALVA compile failures", "",
              "| Task | Request | Cumulative tokens | Requests left | Token headroom | Category | Code | Returned to model |",
              "|---|---:|---:|---:|---:|---|---|---|"]
    for row in first_failures:
        report.append(f"| {row['task']} | {row['generation_ordinal']} | {row['actual_cumulative_tokens']} | {row['remaining_request_slots']} | {row['remaining_token_headroom']} | {row['diagnostic']['category']} | {row['diagnostic']['code']} | {str(row['diagnostic_returned_to_model']).lower()} |")
    report += ["", "W02-1 first became invalid when an export named an as-yet undefined function. Later edits changed the failure to `E_PARSE_001`; that later parser diagnostic was delivered after all three edits, but the first `E_MODULE_002` diagnostic was not. W02-2's only edit produced `E_PARSE_001` and no check diagnostic was returned to the model.", "",
               "## Exact accepted-edit replay", "",
               "| Slot | Edit | Request | File | Declaration | In slice | Check | Diagnostic | Returned originally |",
               "|---|---:|---:|---|---|---|---|---|---|"]
    for slot in replay:
        for edit in slot["edits"]:
            diagnostic = "—" if not edit["diagnostic"] else f"{edit['diagnostic']['category']} / {edit['diagnostic']['code'] or 'no-code'}"
            report.append(f"| {slot['slot']} | {edit['edit_ordinal']} | {edit['request_ordinal']} | `{edit['path']}` | `{edit['affected_declaration']}` | {str(edit['inside_reference_slice']).lower()} | {edit['check']} | {diagnostic} | {str(edit['diagnostic_returned_to_model_in_original_trajectory']).lower()} |")
    report += ["", "All 11 accepted edits replayed with the original revision and exact bytes. Every replayed revision and final source matched the frozen trajectory. Python's first accepted edit was check-valid in all three tasks; W02-2 then made one additional check-valid repair edit, and all three Python trajectories closed with check/test PASS. This is descriptive reference replay, not superiority evidence.", "",
               "## Repair windows", "",
               "| Slot | First edit request | Requests left | Headroom before/after | Later model turns | Later checks/tests | Later accepted edits | Diagnostics delivered |",
               "|---|---:|---:|---:|---:|---:|---:|---:|"]
    for row in windows:
        report.append(f"| {row['slot']} | {row['first_accepted_edit_request']} | {row['requests_remaining']} | {row['token_headroom_before_request']} / {row['token_headroom_after_dispatch']} | {row['post_edit_model_turns']} | {row['post_edit_checks']} / {row['post_edit_tests']} | {row['post_edit_repair_edits']} | {len(row['diagnostics_delivered'])} |")
    report += ["", "## W02-3 ALVA behavior", "",
               "The final source compiled and retained B1–B11 and C1–C11, but none of the six independently replayed W02-3 requirement subcases passed.", "",
               "| Subcase | Requirement family | Status | Non-writing | Decision parity |",
               "|---|---|---|---|---|"]
    for row in w02_3_behavior["subcases"]:
        report.append(f"| {row['subcase']} | {row['requirement_family']} | {row['status']} | {str(row['filesystem_unchanged']).lower()} | {str(row.get('preview_normal_parity', False)).lower()} |")
    report += ["", "## Bounded mechanism interpretation", "",
               f"- W02-1: `{', '.join(alva_mechanisms['W02-1'])}`",
               f"- W02-2: `{', '.join(alva_mechanisms['W02-2'])}`",
               f"- W02-3: `{', '.join(alva_mechanisms['W02-3'])}`", "",
               "These labels describe compatible evidence, not proven causes. Late action is present in all three ALVA trajectories; persistent construction failure distinguishes W02-1/2, while W02-3 reaches a compiling, regression-preserving but behaviorally incomplete state.", "",
               "## Next research node — B", "",
               "Design, but do not execute, a staged-checked-edit study: keep the same source authority, tasks, model, budget, tools, and acceptance, while delivering an ordinary check result immediately after each accepted edit before the next edit. It must not auto-repair or block a necessary follow-up edit merely because an intermediate multi-edit state is invalid. W02-3 remains a behavioral control.", ""]
    (HERE / "REPORT.md").write_text("\n".join(report), encoding="utf-8", newline="\n")
    checks = {"six_archive_hashes": all(all(row.values()) for row in archive_validation.values()),
              "six_slots_replayed": len(replay) == 6,
              "all_baselines_exact": all(row["baseline_matches_frozen"] for row in replay),
              "all_accepted_edits_replayed": sum(row["accepted_edits"] for row in replay) == 11 and all(all(edit["replay_edit_ok"] for edit in row["edits"]) for row in replay),
              "all_edit_revisions_exact": all(all(edit["replay_revision_matches_frozen"] for edit in row["edits"]) for row in replay),
              "all_final_revisions_exact": all(row["final_revision_matches_frozen"] for row in replay),
              "all_final_source_bytes_exact": all(row["final_source_bytes_match_archive"] for row in replay),
              "w02_3_six_subcases": len(w02_3_behavior["subcases"]) == 6,
              "generation_calls_zero": True, "replication_not_started": True}
    save(HERE / "VALIDATION.json", {"schema": "alva.cl-mech-01.validation.v1", "status": "PASS" if all(checks.values()) else "FAIL",
                                    "checks": checks, "archive_validation": archive_validation,
                                    "model_generation_calls": 0, "input_token_counter_calls": 0})
    print(json.dumps({"validation": "PASS" if all(checks.values()) else "FAIL", "mechanisms": alva_mechanisms,
                      "first_compile_failures": first_failures, "w02_3": w02_3_behavior,
                      "next": recommendation["choice"]}, ensure_ascii=False, indent=2))
    if not all(checks.values()):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
