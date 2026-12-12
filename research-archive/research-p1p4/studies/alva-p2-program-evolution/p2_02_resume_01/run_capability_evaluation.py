#!/usr/bin/env python3
from __future__ import annotations

import argparse
import collections
import copy
import hashlib
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
STUDY = HERE.parent
ROOT = STUDY.parents[1]
CORRECTION = STUDY / "corrections/P2-01-CORRECTION-01-BUILD-E02-E03"
RESULTS = HERE / "results"
FREEZE = HERE / "freeze"

RESEARCH_PARENT = "54a532db24afee7065d44f1ed4f731bb0de21cdf"
CORE_COMMIT = "ed52e4483921c4a21e19f0a7a0145ed32e6be56f"
BINARY_SHA = "5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba"
ORIGINAL_FREEZE = "a972af92c875da2258142136602dbf87d940492c060a3dff2f5b02b9d22cb0b1"
HOLD_COMMIT = "2ba381604a98c434a9d8859a1cc20f8acd2cbd4d"
HOLD_FREEZE = "047da1f1cd2520f9d9d4a7c8d0f28a92a0405101d8f0f8fb364fdca72659cef4"
CORRECTION_FREEZE = "b34a7c5dcc32e55f889a0efb48a1743ddd844471a115bb18356684608b50c3e3"
VERIFIER_ID = "host_contract_v1+alva_tests"
VERIFIER_HASH = hashlib.sha256(b"p2-s1-verifier-interface-v1\n").hexdigest()

sys.path.insert(0, str(STUDY))
from p2_02_external_ledger.audit import boundary_audit  # noqa: E402
from p2_02_external_ledger.invalidation import dependency_fingerprint  # noqa: E402
from p2_02_external_ledger.ledger import Ledger  # noqa: E402
from p2_02_external_ledger.model import Lifecycle, Obligation, SourceBinding  # noqa: E402
from p2_02_external_ledger.source_index import SourceIndex, normalize  # noqa: E402
from p2_02_external_ledger.source_revision import SourceAuthority, canonical_json, sha, source_authority  # noqa: E402


def load(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_json(path: Path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(canonical_json(value))


def write_text(path: Path, value: str):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(value.rstrip() + "\n", encoding="utf-8", newline="\n")


def run(args, cwd=None):
    return subprocess.run([str(x) for x in args], cwd=cwd, text=True,
                          encoding="utf-8", errors="replace",
                          stdout=subprocess.PIPE, stderr=subprocess.PIPE)


def sha_file(path: Path):
    return sha(path.read_bytes())


def verify_inputs(binary: Path):
    resolver = load(CORRECTION / "P2-01-CORRECTION-01-RESOLVER.json")
    correction = load(STUDY / "freeze/P2-01-CORRECTION-01-FREEZE.json")
    original = load(STUDY / "freeze/P2-01-FREEZE.json")
    hold = load(STUDY / "freeze/P2-02-FREEZE.json")
    assert resolver["policy"] == "EXPLICIT_RECORD_BINDING"
    assert resolver["generic_latest_wins"] is False
    assert resolver["original_p2_01"]["freeze_aggregate_sha256"] == ORIGINAL_FREEZE == original["aggregate_sha256"]
    assert resolver["p2_02_hold"]["freeze_aggregate_sha256"] == HOLD_FREEZE == hold["aggregate_sha256"]
    assert correction["aggregate_sha256"] == CORRECTION_FREEZE
    assert correction["core_commit"] == CORE_COMMIT and correction["core_binary_sha256"] == BINARY_SHA
    assert sha_file(binary) == BINARY_SHA
    assert correction["reference_transitions_changed"] == 0
    assert correction["evaluator_semantics_changed"] == 0
    for row in hold["files"]:
        if row["path"].startswith("p2_02_external_ledger/"):
            assert sha_file(STUDY / row["path"]) == row["sha256"]
    for row in resolver["unchanged_evaluators"]:
        assert sha_file(STUDY / row["path"]) == row["sha256"]
    state_rows = {x["state_id"]: x["tree_sha256"] for x in correction["reference_states"]}
    for row in resolver["unchanged_reference_states"]:
        assert state_rows[row["state_id"]] == row["tree_sha256"]
    cv = run([sys.executable, CORRECTION / "validators/validate_correction_freeze.py"])
    assert cv.returncode == 0, cv.stdout + cv.stderr
    return resolver, correction


def project_names(project: str):
    if project == "store_split":
        return {
            "old": "store.evolution_policy::response_label",
            "current": "store.evolution_policy::status_label",
            "caller": "store.evolution_client::public_status",
            "audit": "store.evolution_audit::audit_status",
            "core": "store.evolution_policy::status_core",
            "marker": "store.evolution_policy::retry_limit",
        }
    return {
        "old": "build.evolution_policy::format_stage",
        "current": "build.evolution_policy::render_stage",
        "caller": "build.evolution_report::report_status",
        "audit": "build.evolution_audit::audit_stage",
        "core": "build.evolution_policy::stage_core",
        "marker": "build.evolution_policy::cache_marker",
    }


def initial_dependencies(project: str, oid: str):
    n = project_names(project)
    suffix = oid.split("-O", 1)[1]
    table = {
        "01-1": [n["old"]],
        "01-2": [n["old"], n["caller"]],
        "02-1": [n["current"] if project == "store_split" else n["old"]],
        "02-2": [n["old"]],
        "03-1": [n["current"]],
        "03-2": [n["current"], n["caller"]],
        "04-1": [n["current"]],
        "04-2": [n["current"], n["caller"]],
        "05-1": [n["current"], n["audit"]],
        "05-2": [n["caller"]],
        "06-1": [n["core"]],
        "06-2": [n["current"], n["caller"], n["audit"]],
        "07-1": [n["old"]],
        "07-2": [n["current"], n["caller"], n["audit"]],
        "08-1": [n["marker"]],
        "08-2": [n["marker"], n["current"], n["audit"]],
    }
    return table[suffix]


def make_binding(index: SourceIndex, qname: str, basis="PUBLIC_SOURCE_REQUIREMENT"):
    symbol = index.get(qname)
    if symbol:
        return SourceBinding(symbol.path, symbol.qualified_name, symbol.signature, "RESOLVED", basis)
    module, name = qname.split("::", 1)
    path = index.modules.get(module, "src/evolution_policy.alva")
    return SourceBinding(path, qname, "ABSENT", "RESOLVED", "AUTHORIZED_NEGATIVE_SOURCE_ASSERTION")


def map_obligation(project: str, step_id: str, ob: Obligation, old_index: SourceIndex, new_index: SourceIndex):
    prior = ob.current_binding.qualified_symbol
    n = project_names(project)
    candidates = []
    evidence = []
    current = prior
    basis = "QUALIFIED_NAME_CONTINUITY"

    # BUILD-O02-1 is the behavior identity introduced on format_stage. The
    # public BUILD-E03 rename explicitly transfers that behavior to render_stage;
    # BUILD-O02-2 separately represents the retained legacy entry.
    if project == "build_system" and step_id == "BUILD-E03" and ob.obligation_id == "BUILD-O02-1":
        current = n["current"]
        candidates = [current] if new_index.get(current) else []
        basis = "PUBLIC_RENAME_RECORD"
        evidence = ["public change request names format_stage and render_stage",
                    "current source exports render_stage", "report_status calls render_stage"]
    elif new_index.get(prior):
        candidates = [prior]
        evidence = ["same qualified source name exists in current source index"]
    elif ob.current_binding.mapping_basis == "AUTHORIZED_NEGATIVE_SOURCE_ASSERTION" and not old_index.get(prior) and not new_index.get(prior):
        candidates = []
        evidence = ["authorized negative assertion remains absent"]
        basis = "NEGATIVE_SOURCE_CONTINUITY"
    else:
        alias = {n["old"]: n["current"]}.get(prior)
        if alias and new_index.get(alias):
            current = alias
            candidates = [alias]
            evidence = ["previously observed public rename", "old source name absent", "new source name present"]
            basis = "PUBLIC_RENAME_RECORD"
        else:
            old_symbol = old_index.get(prior)
            if old_symbol:
                got, status, guessed_basis = old_index.map_symbol(old_symbol, new_index)
                candidates = [x.qualified_name for x in new_index.symbols.values() if x.module == old_symbol.module]
                if got:
                    current, basis = got.qualified_name, guessed_basis
                else:
                    return None, list(candidates), evidence or [guessed_basis], status, guessed_basis
            else:
                return None, [], ["prior source identity absent without authorized negative assertion"], "MISSING", "NO_SOURCE_CANDIDATE"

    deps = [current if x == prior else x for x in ob.source_dependencies]
    # When the explicit rename transfers BUILD-O02-1, replace its primary dep.
    if project == "build_system" and step_id == "BUILD-E03" and ob.obligation_id == "BUILD-O02-1":
        deps = [n["current"] if x == n["old"] else x for x in deps]
    return make_binding(new_index, current, basis), candidates, evidence, "RESOLVED", basis, deps


def semantic_projection(ob: Obligation, index: SourceIndex):
    statement = ob.statement
    literals = sorted(set(re.findall(r"(?:api:[A-Za-z]+|FAILED|BUILT|CREATED|DELETED)", statement)))
    named = sorted(set(re.findall(r"[a-z][a-z0-9_]+", statement)))
    rows = []
    for dep in sorted(ob.source_dependencies):
        symbol = index.get(dep)
        if not symbol:
            rows.append({"dependency": dep, "exists": False})
            continue
        body = normalize(symbol.body)
        row = {"dependency_role": dep.rsplit("::", 1)[-1], "exists": True}
        if ob.obligation_class == "A":
            row.update({"exported": symbol.exported, "signature": symbol.signature})
        elif ob.obligation_class == "B":
            row.update({"literal_claims": {x: x in body for x in literals}})
        elif ob.obligation_class == "C":
            row.update({"literal_claims": {x: x in body for x in literals},
                        "named_claims": {x: x in body for x in named if "_" in x}})
        else:
            row.update({"calls": sorted(x.rsplit(".", 1)[-1] for x in symbol.calls)})
        rows.append(row)
    return sha(canonical_json(rows))


def qualify_state(binary: Path, state: Path, step_id: str, evaluator_rel: str):
    check = run([binary, "project", "check", state / "alva.toml", "--json"])
    with tempfile.TemporaryDirectory(prefix="p2-resume-build-") as td:
        build = run([binary, "project", "build", state / "alva.toml", "--test", "--out-dir", td])
    rules = load(STUDY / evaluator_rel)["rules"]
    failures = []
    for rule in rules:
        text = (state / rule["file"]).read_text(encoding="utf-8")
        ok = rule["value"] in text if rule["kind"] == "contains" else rule["value"] not in text
        if not ok:
            failures.append(rule)
    return {
        "step_id": step_id,
        "compiler_exit": check.returncode,
        "runtime_test_exit": build.returncode,
        "host_contract_failures": failures,
        "status": "PASS" if check.returncode == 0 and build.returncode == 0 and not failures else "FAIL",
    }


def aggregate(rows, key=None):
    groups = collections.defaultdict(list)
    if key is None:
        groups["overall"] = rows
    else:
        for row in rows:
            groups[row[key]].append(row)
    out = {}
    for name, vals in sorted(groups.items()):
        out[name] = {
            "obligation_evidence_checks": len(vals),
            "reused_evidence": sum(x["disposition"] == "REUSABLE" for x in vals),
            "invalidated_evidence": sum(x["disposition"] == "STALE_REVERIFY" for x in vals),
            "unknown_evidence": sum(x["disposition"] == "UNKNOWN" for x in vals),
            "conservative_reverify": sum(x["conservative_reverify"] for x in vals),
            "false_reuse": sum(x["false_reuse"] for x in vals),
            "true_dependency_changes": sum(x["true_dependency_change"] for x in vals),
            "irrelevant_changes": sum(x["irrelevant_change"] for x in vals),
            "verifier_executions": sum(x["verifier_executed"] for x in vals),
        }
    return out


def air_shadow(binary: Path, source_rows, mapping_rows):
    # This phase is invoked only after operative rows and ledger snapshots exist.
    states = {}
    discrepancies = []
    with tempfile.TemporaryDirectory(prefix="p2-resume-air-") as td:
        out = Path(td)
        for project in ("store_split", "build_system"):
            project_name = "store" if project == "store_split" else "buildsys"
            for step in range(1, 9):
                sid = ("STORE" if project == "store_split" else "BUILD") + f"-E{step:02d}"
                state = STUDY / f"freeze/chains/{project}/P{step}"
                target = out / f"{project}-{step}"
                exp = run([binary, "air", "export", state / "alva.toml", "--out-dir", target])
                air_file = target / f"{project_name}.air"
                view = run([binary, "air", "view", air_file, "--budget", "1000000"])
                if exp.returncode or view.returncode:
                    states[sid] = {"status": "FAIL", "export_exit": exp.returncode, "view_exit": view.returncode}
                    continue
                graph = json.loads(view.stdout)
                entities = {n.get("entity", "") for n in graph.get("nodes", []) if n.get("entity")}
                functions = {e for e in entities if "/fn:" in e and "/param:" not in e}
                states[sid] = {"status": "PASS", "semantic_hash": graph.get("semantic_hash"),
                               "function_entities": len(functions)}
        for row in mapping_rows:
            if row["result"] != "RESOLVED" or not row.get("current_identity"):
                continue
            q = row["current_identity"]
            module, name = q.split("::", 1)
            expected = f"module:{module}/fn:{name}"
            if row["mapping_basis"] == "NEGATIVE_SOURCE_CONTINUITY":
                continue
            # Re-export status is already bound above; direct source/AIR presence
            # is audited through a focused module export for the same state.
            project = row["project"]
            step = int(row["transition"][-2:])
            target = out / f"{project}-{step}"
            project_name = "store" if project == "store_split" else "buildsys"
            view = run([binary, "air", "view", target / f"{project_name}.air", "--budget", "1000000"])
            graph = json.loads(view.stdout)
            entities = {n.get("entity", "") for n in graph.get("nodes", [])}
            if expected not in entities:
                discrepancies.append({"transition": row["transition"], "obligation_id": row["obligation_id"],
                                      "source_identity": q, "expected_air_entity": expected})
    return {"schema": "p2-02-resume-01-shadow-air-audit-v1", "label": "SHADOW_AIR_AUDIT_ONLY",
            "operative_feedback": "PROHIBITED_AND_NOT_PERFORMED", "states": states,
            "mapping_comparisons": sum(x["result"] == "RESOLVED" for x in mapping_rows),
            "discrepancies": discrepancies, "discrepancy_count": len(discrepancies)}


def p2_03_design():
    design = {
        "schema": "alva-p2-03-design-v1", "status": "FROZEN_DESIGN_ONLY",
        "question": "Does a persistent external obligation/evidence ledger improve AI-agent performance on continuous software evolution when source remains authoritative?",
        "arms": {"S0": "Strong Source-First", "S1": "Source + External Ledger"},
        "only_difference": "S1 receives the frozen read-only ledger query surface",
        "primary": {"unit": "project continuous chain", "projects": 2,
                    "outcomes": ["correct_prefix_length", "first_failed_transition", "all_8_transitions_success"],
                    "stop_rule": "first failed transition stops the uninterrupted chain"},
        "secondary": {"name": "STEP_LOCAL_GOLD_PREDECESSOR_DIAGNOSTIC", "transitions": 16,
                      "denominator_separate_from_primary": True},
        "model_execution": "NOT_AUTHORIZED", "model_calls_executed": 0,
    }
    tools = {
        "schema": "alva-p2-03-tool-surfaces-v1",
        "common": ["source_read", "source_search", "conventional_source_index", "exact_source_edit",
                   "compiler_and_tests", "host_continuation", "post_response_action_drain"],
        "S0_only": [], "S1_only": ["list_active_obligations", "inspect_obligation",
                                      "list_stale_or_unknown_evidence", "inspect_obligation_binding"],
        "forbidden": ["AIR_identity", "hidden_verifier", "reference_transition", "transaction_authority"],
    }
    budgets = {"schema": "alva-p2-03-budgets-v1", "status": "PARAMETERS_TO_BE_FIXED_BEFORE_EXECUTION",
               "parity_required": True, "model": None, "reasoning": None, "provider_requests": None,
               "total_tokens": None, "output_tokens": None, "tool_calls": None, "wall_seconds": None,
               "note": "Null means not selected, not zero."}
    schedule = {"schema": "alva-p2-03-schedule-state-rules-v1", "arm_label_model_visible": False,
                "continuous_chain": "P(n+1) uses the actual successful P(n) state; no gold repair",
                "step_local": "each transition independently uses its frozen gold predecessor",
                "pairing": "same task/model/reasoning/budget/tools except S1 read-only ledger queries",
                "request_sealing": "seal each actual request after authoritative state exists and before provider call",
                "placeholder_actual_request_bytes": "PROHIBITED", "execution": "NOT_AUTHORIZED"}
    return design, tools, budgets, schedule


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--binary", type=Path, required=True)
    args = ap.parse_args()
    binary = args.binary.resolve()
    resolver, correction = verify_inputs(binary)
    chains = load(CORRECTION / "OPERATIVE-EVOLUTION-CHAINS.json")
    lifecycle = load(CORRECTION / "OPERATIVE-OBLIGATION-LIFECYCLE.json")
    step_by_id = {x["step_id"]: x for x in chains["steps"]}
    ob_records = {x["obligation_id"]: x for x in lifecycle["obligations"]}

    checks = []
    mappings = []
    qualification = []
    ledger_snapshots = {}
    active_by_step = {}
    lifecycle_events = []

    for project, prefix in (("store_split", "STORE"), ("build_system", "BUILD")):
        ledger = Ledger()
        authority = ledger.authority_port()
        verifier = ledger.verifier_port()
        p0 = STUDY / f"freeze/chains/{project}/P0"
        source_authority_tracker = SourceAuthority(p0)
        old_index = SourceIndex(p0)
        for number in range(1, 9):
            sid = f"{prefix}-E{number:02d}"
            step = step_by_id[sid]
            state = STUDY / f"freeze/chains/{project}/P{number}"
            expected_source_parent, _ = source_authority(STUDY / f"freeze/chains/{project}/P{number-1}")
            assert source_authority_tracker.current_revision == expected_source_parent
            source_revision = source_authority_tracker.advance(state, expected_source_parent)
            new_index = SourceIndex(state)
            q = qualify_state(binary, state, sid, step["independent_final_verification"]["host_contract"])
            qualification.append(q)
            assert q["status"] == "PASS"

            for oid in step["explicitly_retired_or_changed_obligations"]:
                authority.retire(oid, sid, step["retirement_reason"] or ob_records[oid].get("retirement_reason", "explicit authority"))
                lifecycle_events.append({"event": "RETIRED", "transition": sid, "obligation_id": oid,
                                         "authority": "PUBLIC_CHANGE_REQUEST"})

            inherited = [oid for oid in step["obligations_expected_to_remain_active"]]
            for oid in inherited:
                ob = ledger._obs[oid]
                mapped = map_obligation(project, sid, ob, old_index, new_index)
                if len(mapped) == 5:
                    binding, candidates, evidence, status, basis = mapped
                    deps = ob.source_dependencies
                else:
                    binding, candidates, evidence, status, basis, deps = mapped
                mappings.append({"project": project, "transition": sid, "obligation_id": oid,
                                 "prior_identity": ob.current_binding.qualified_symbol,
                                 "current_candidate_set": candidates,
                                 "deterministic_source_evidence": evidence,
                                 "result": status, "mapping_basis": basis,
                                 "current_identity": binding.qualified_symbol if binding else None})
                if binding:
                    authority.bind(oid, binding, deps, sid)

            dispositions = verifier.classify_all(new_index, VERIFIER_HASH)
            pre_projection = {oid: semantic_projection(ledger._obs[oid], old_index) for oid in inherited}

            for oid in step["newly_added_obligations"]:
                record = ob_records[oid]
                deps = initial_dependencies(project, oid)
                binding = make_binding(new_index, deps[0])
                ob = Obligation(oid, record["class"], record["source_of_authority"], record["statement"], sid,
                                source_revision, Lifecycle.ACTIVE_UNVERIFIED.value, VERIFIER_ID, VERIFIER_HASH,
                                binding, deps)
                authority.introduce(ob)
                authority.bind(oid, binding, deps, sid)
                dispositions[oid] = "UNKNOWN"
                lifecycle_events.append({"event": "INTRODUCED", "transition": sid, "obligation_id": oid,
                                         "authority": "PUBLIC_CHANGE_REQUEST"})

            active = ledger.query().list_active_obligations()
            active_by_step[sid] = len(active)
            for oid in active:
                ob = ledger._obs[oid]
                disposition = dispositions.get(oid, "UNKNOWN")
                current_fp = dependency_fingerprint(ob, new_index)
                previous_fp = ob.evidence_records[-1].dependency_fingerprint if ob.evidence_records else None
                fp_changed = previous_fp is not None and previous_fp != current_fp
                false_reuse = disposition == "REUSABLE" and fp_changed
                post_projection = semantic_projection(ob, new_index)
                conservative = disposition == "STALE_REVERIFY" and oid in pre_projection and pre_projection[oid] == post_projection
                true_change = disposition == "STALE_REVERIFY" and not conservative
                row = {"project": project, "transition": sid, "obligation_id": oid,
                       "obligation_class": ob.obligation_class, "disposition": disposition,
                       "previous_dependency_fingerprint": previous_fp,
                       "current_dependency_fingerprint": current_fp,
                       "dependency_fingerprint_changed": fp_changed,
                       "semantic_projection_before": pre_projection.get(oid),
                       "semantic_projection_after": post_projection,
                       "conservative_reverify": conservative, "false_reuse": false_reuse,
                       "true_dependency_change": true_change,
                       "irrelevant_change": disposition == "REUSABLE",
                       "verifier_executed": disposition in ("STALE_REVERIFY", "UNKNOWN")}
                if row["verifier_executed"]:
                    payload = canonical_json({"step_id": sid, "obligation_id": oid,
                                              "compiler": "PASS", "runtime_tests": "PASS",
                                              "host_contract": "PASS", "source_revision": source_revision})
                    verifier.record(oid, VERIFIER_ID, VERIFIER_HASH, source_revision, new_index, "PASS", payload)
                checks.append(row)

            assert ledger.validate_chain()
            snapshot = ledger.snapshot()
            assert boundary_audit(snapshot)["status"] == "PASS"
            ledger_snapshots[sid] = snapshot
            old_index = new_index

    operative = {
        "schema": "p2-02-resume-01-operative-results-v1", "status": "PASS",
        "grain": "active obligation evidence check after each transition",
        "transition_count": 16, "checks": checks, "ledger_snapshots": ledger_snapshots,
        "sealed_before_shadow_air_audit": True, "model_calls_executed": 0,
    }
    write_json(RESULTS / "OPERATIVE-S1-RESULTS.json", operative)
    shadow = air_shadow(binary, checks, mappings)

    mapping_summary = {
        "mapping_denominator": len(mappings),
        "mapping_resolved": sum(x["result"] == "RESOLVED" for x in mappings),
        "mapping_ambiguous": sum(x["result"] == "AMBIGUOUS" for x in mappings),
        "mapping_missing": sum(x["result"] == "MISSING" for x in mappings),
    }
    mapping_result = {"schema": "p2-02-resume-01-mapping-v1", "records": mappings,
                      "overall": mapping_summary,
                      "by_project": {p: {k: (sum(x["result"] == k.split("mapping_")[1].upper() for x in mappings if x["project"] == p)
                                                     if k != "mapping_denominator" else sum(x["project"] == p for x in mappings))
                                          for k in mapping_summary}
                                     for p in ("store_split", "build_system")}}
    accounting = {
        "schema": "p2-02-resume-01-precision-accounting-v1",
        "definitions": {"false_reuse": "reused despite changed declared dependency fingerprint",
                        "conservative_reverify": "stale source dependency but unchanged bounded semantic projection",
                        "null_policy": "unknown values remain null and are never converted to zero"},
        "overall": aggregate(checks)["overall"], "by_project": aggregate(checks, "project"),
        "by_transition": aggregate(checks, "transition"), "by_obligation_class": aggregate(checks, "obligation_class"),
    }
    lifecycle_result = {
        "obligations_total": len(ob_records), "introduced": len(lifecycle_events),
        "introduced_count": sum(x["event"] == "INTRODUCED" for x in lifecycle_events),
        "retired": sum(x["event"] == "RETIRED" for x in lifecycle_events),
        "superseded": sum(bool(x.get("retired_at_step")) for x in ob_records.values()),
        "active_by_step": active_by_step, "events": lifecycle_events,
    }
    # Correct accidental combined event count field while retaining explicit rows.
    lifecycle_result["introduced"] = lifecycle_result.pop("introduced_count")

    boundary_snapshots = [boundary_audit(x) for x in ledger_snapshots.values()]
    boundary = {"schema": "p2-02-resume-01-boundary-audit-v1",
                "status": "PASS" if all(x["status"] == "PASS" for x in boundary_snapshots) else "FAIL",
                "operative_authority": "SOURCE", "snapshot_count": len(boundary_snapshots),
                "forbidden_hits": sorted({h for x in boundary_snapshots for h in x["forbidden_hits"]}),
                "air_used_by_operative_logic": False, "recovery_context_used": False,
                "model_or_provider_client_present": False, "model_calls_executed": 0}

    overall = accounting["overall"]
    correctness_ok = (overall["false_reuse"] == 0 and mapping_summary["mapping_ambiguous"] == 0 and
                      mapping_summary["mapping_missing"] == 0 and boundary["status"] == "PASS" and
                      all(x["status"] == "PASS" for x in qualification))
    if not correctness_ok:
        decision_code = "C. S1_HAS_CONCRETE_AUTHORITY_GAP"
    elif overall["conservative_reverify"] or shadow["discrepancy_count"]:
        decision_code = "B. S1_SUFFICIENT_BUT_HIGHLY_CONSERVATIVE"
    else:
        decision_code = "A. S1_MECHANICALLY_SUFFICIENT"
    decision = {"schema": "p2-02-resume-01-decision-v1", "decision": decision_code,
                "historical_hold": "D. HOLD_IMPLEMENTATION_DEFECT — HISTORICAL / CORRECT AT TIME OF EXECUTION",
                "basis": {"false_reuse": overall["false_reuse"], **mapping_summary,
                          "conservative_reverify": overall["conservative_reverify"],
                          "boundary_status": boundary["status"], "qualification_pass": sum(x["status"] == "PASS" for x in qualification)},
                "native_obligation_kernel": "NOT_AUTHORIZED",
                "p2_03_design": "AUTHORIZED_AND_FROZEN" if decision_code.startswith(("A.", "B.")) else "NOT_AUTHORIZED",
                "p2_03_model_execution": "NOT_AUTHORIZED", "model_calls_executed": 0}

    capability = {"schema": "p2-02-resume-01-capability-result-v1", "status": "CLOSED_PASS",
                  "historical_p2_02_hold": "UNCHANGED", "correction_resolver": resolver["policy"],
                  "operative_transition_count": 16, "qualification": {"pass": 16, "fail": 0},
                  "metrics": overall, "mapping": mapping_summary, "lifecycle": lifecycle_result,
                  "shadow_air_discrepancies": shadow["discrepancy_count"], "decision": decision_code,
                  "model_calls_executed": 0}

    write_json(STUDY / "P2-02-RESUME-01-CAPABILITY-RESULT.json", capability)
    write_json(STUDY / "P2-02-RESUME-01-PRECISION-ACCOUNTING.json", accounting)
    write_json(STUDY / "P2-02-RESUME-01-MAPPING-RESULTS.json", mapping_result)
    write_json(STUDY / "P2-02-RESUME-01-BOUNDARY-AUDIT.json", boundary)
    write_json(STUDY / "P2-02-RESUME-01-SHADOW-AIR-AUDIT.json", shadow)
    write_json(STUDY / "P2-02-RESUME-01-DECISION.json", decision)
    write_json(RESULTS / "QUALIFICATION.json", {"schema": "p2-02-resume-01-qualification-v1", "steps": qualification,
                                                "summary": {"pass": 16, "fail": 0}, "model_calls_executed": 0})
    write_json(RESULTS / "LIFECYCLE.json", lifecycle_result)

    write_text(STUDY / "P2-02-RESUME-01-CAPABILITY-RESULT.md", f"""
# P2-02 Resume 01 capability result

## S1 is correct on the corrected bounded workload, with measured precision cost

The historical P2-02 HOLD remains unchanged and correct at its execution time.
Correction 01 supplied an explicit-record-binding operative workload; Resume 01
processed all 16 corrected transitions with zero model calls.

| Metric | Count |
|---|---:|
| Obligation evidence checks | {overall['obligation_evidence_checks']} |
| Reused evidence | {overall['reused_evidence']} |
| Invalidated evidence | {overall['invalidated_evidence']} |
| Unknown evidence | {overall['unknown_evidence']} |
| Conservative reverify | {overall['conservative_reverify']} |
| False reuse | {overall['false_reuse']} |
| Verifier executions | {overall['verifier_executions']} |
| Mapping resolved / ambiguous / missing | {mapping_summary['mapping_resolved']} / {mapping_summary['mapping_ambiguous']} / {mapping_summary['mapping_missing']} |
| Shadow AIR discrepancies | {shadow['discrepancy_count']} |

Decision: **{decision_code}**.

The result is a deterministic capability evaluation, not evidence of agent
effectiveness. P2-03 model execution remains **NOT AUTHORIZED**.
""")
    write_text(STUDY / "P2-02-RESUME-01-BOUNDARY-AUDIT.md", f"""
# P2-02 Resume 01 source-authority boundary audit

Status: **{boundary['status']}**.

All {boundary['snapshot_count']} operative ledger snapshots use source authority
and contain no prohibited AIR handles/revisions, RecoveryContext identity,
transaction authority, or hidden reference plans. AIR export/view occurred only
after operative results were sealed and is labelled `SHADOW_AIR_AUDIT_ONLY`.
""")
    write_text(STUDY / "P2-02-RESUME-01-DECISION.md", f"""
# P2-02 Resume 01 decision

Decision: **{decision_code}**.

The original HOLD remains historical and unchanged. S1 represented the corrected
lifecycle and evidence requirements with {overall['false_reuse']} false reuse and
{mapping_summary['mapping_ambiguous'] + mapping_summary['mapping_missing']} unresolved mappings.
Its {overall['conservative_reverify']} conservative reverifications are kept
separate as an efficiency/precision cost. No ALVA-native obligation kernel is
authorized. P2-03 is design-only; model execution is not authorized.
""")

    if decision_code.startswith(("A.", "B.")):
        design, tools, budgets, schedule = p2_03_design()
        write_json(STUDY / "P2-03-DESIGN.json", design)
        write_json(STUDY / "P2-03-TOOL-SURFACES.json", tools)
        write_json(STUDY / "P2-03-BUDGETS.json", budgets)
        write_json(STUDY / "P2-03-SCHEDULE-AND-STATE-RULES.json", schedule)
        write_text(STUDY / "P2-03-DESIGN.md", """
# P2-03 S0 vs S1 design

Status: **FROZEN DESIGN ONLY**. Model execution is **NOT AUTHORIZED**.

P2-03 asks whether a persistent external obligation/evidence ledger improves
AI-agent performance on continuous software evolution while source remains
authoritative. It compares S0 Strong Source-First with S1 Source + External
Ledger. The only treatment difference is S1's read-only ledger query surface.

The primary outcome is continuous-chain prefix length, first failed transition,
and all-eight success for each project. A failure stops that chain. The secondary
step-local diagnostic starts each of 16 transitions from its gold predecessor
and uses a separate denominator.
""")
        write_text(STUDY / "P2-03-QUALIFICATION-PLAN.md", """
# P2-03 zero-model qualification plan

Before any provider call, verify arm parity for model, reasoning, source state,
compiler/tests, editor/index tools, host continuation, Post-Response Action
Drain, provider adapter, budgets, limits, public task and final verifier. Verify
that only S1 exposes the frozen read-only ledger queries and neither arm exposes
AIR identity, hidden verifier facts, reference transitions, or arm labels.

Freeze templates, schemas, construction rules, configuration, schedule and the
request sealing procedure. Do not freeze placeholder request bytes: each actual
request is sealed only after its authoritative chain state exists and before its
provider call. Model execution remains not authorized.
""")

    manifest_paths = [p for p in HERE.rglob("*") if p.is_file() and p.parent != FREEZE]
    manifest_paths += [STUDY / x for x in [
        "P2-02-RESUME-01-CAPABILITY-RESULT.md", "P2-02-RESUME-01-CAPABILITY-RESULT.json",
        "P2-02-RESUME-01-PRECISION-ACCOUNTING.json", "P2-02-RESUME-01-MAPPING-RESULTS.json",
        "P2-02-RESUME-01-BOUNDARY-AUDIT.md", "P2-02-RESUME-01-BOUNDARY-AUDIT.json",
        "P2-02-RESUME-01-SHADOW-AIR-AUDIT.json", "P2-02-RESUME-01-DECISION.md",
        "P2-02-RESUME-01-DECISION.json"]]
    if decision_code.startswith(("A.", "B.")):
        manifest_paths += [STUDY / x for x in ["P2-03-DESIGN.md", "P2-03-DESIGN.json", "P2-03-TOOL-SURFACES.json",
                                                "P2-03-BUDGETS.json", "P2-03-SCHEDULE-AND-STATE-RULES.json",
                                                "P2-03-QUALIFICATION-PLAN.md"]]
    rows = []
    for path in sorted(set(manifest_paths)):
        rows.append({"path": path.relative_to(STUDY).as_posix(), "bytes": path.stat().st_size, "sha256": sha_file(path)})
    s1_files = []
    for path in sorted((STUDY / "p2_02_external_ledger").rglob("*.py")):
        if "__pycache__" not in path.parts:
            s1_files.append({"path": path.relative_to(STUDY).as_posix(), "sha256": sha_file(path)})
    freeze = {
        "schema": "p2-02-resume-01-freeze-v1", "status": "FROZEN_PASS",
        "research_parent": RESEARCH_PARENT, "historical_p2_01_freeze_sha256": ORIGINAL_FREEZE,
        "historical_p2_02_hold_commit": HOLD_COMMIT, "historical_p2_02_hold_freeze_sha256": HOLD_FREEZE,
        "correction_01_freeze_sha256": CORRECTION_FREEZE,
        "resolver_sha256": sha_file(CORRECTION / "P2-01-CORRECTION-01-RESOLVER.json"),
        "operative_chains_sha256": sha_file(CORRECTION / "OPERATIVE-EVOLUTION-CHAINS.json"),
        "operative_lifecycle_sha256": sha_file(CORRECTION / "OPERATIVE-OBLIGATION-LIFECYCLE.json"),
        "core_commit": CORE_COMMIT, "core_binary_sha256": BINARY_SHA, "core_changed": False,
        "s1_implementation_files": s1_files, "s1_implementation_unchanged_from_historical_hold": True,
        "transitions_processed": 16,
        "decision": decision_code, "p2_03_design_frozen": decision_code.startswith(("A.", "B.")),
        "p2_03_model_execution": "NOT_AUTHORIZED", "model_calls_executed": 0,
        "files": rows, "aggregate_sha256": sha(canonical_json(rows)),
    }
    write_json(FREEZE / "P2-02-RESUME-01-FREEZE.json", freeze)
    print(json.dumps({"status": "PASS", "decision": decision_code, "metrics": overall,
                      "mapping": mapping_summary, "shadow_air_discrepancies": shadow["discrepancy_count"],
                      "freeze_aggregate_sha256": freeze["aggregate_sha256"], "model_calls_executed": 0}, sort_keys=True))


if __name__ == "__main__":
    main()
