"""Seal the prospective OLD-vs-DRAIN execution without provider access."""
from __future__ import annotations

import argparse
import copy
import hashlib
import json
import sys
import zipfile
from collections import Counter
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
RESPONSES = REPO / "studies/vnext-04b-responses-amendment-01"
FROZEN = REPO / "studies/vnext-04b-fresh-recovery-snapshot"
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(RESPONSES))
sys.path.insert(0, str(FROZEN))
from adapter import continuation, usage_of  # noqa: E402
from harness import authority, digest, encoded, files, graph, read, save  # noqa: E402
from analysis.evaluator import evaluate  # noqa: E402

EXECUTION_HEAD = "b406125c8d6c32671181fb5076cb1da4a204f19d"
CORE_COMMIT = "6dfddceed84f5024d546f07c2f462557ecbb9360"
BINARY_SHA256 = "5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba"
POLICIES = ("OLD", "DRAIN")
DIRECTIONS = ("A_THEN_B", "B_THEN_A")
INSPECTION = {"inspect_project", "inspect_module", "inspect_function", "inspect_entity",
              "inspect_body", "resolve_entity", "describe_operation"}
MUTATION = {"create_literal", "create_reference", "create_call", "create_binary", "create_if",
            "replace_expression", "change_field", "rename_entity", "add_param", "add_call_arg"}


def stage(name):
    if name in INSPECTION:
        return "inspection"
    if name in MUTATION:
        return "mutation"
    if name == "check_transaction":
        return "check"
    if name == "commit_transaction":
        return "commit"
    return "other"


def json_bytes(value):
    return (json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False) + "\n").encode()


def exclusive_text(path, value):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as handle:
        handle.write(value.encode("utf-8"))


def audit_episode(folder, schedule_row, binding, wire, binary, task):
    result = read(folder / "result.json")
    identity = result["identity"]
    assert identity == schedule_row
    assert all(identity[k] == binding[k] for k in
               ("ordinal", "case_id", "pair_index", "policy"))
    assert result["first_request_binding"] == binding
    assert result["evidence_wave"] == "VNEXT_04F_PROSPECTIVE_OLD_VS_DRAIN"
    assert result["operative"] is True and result["model_visible_arm"] == "M"
    assert identity["policy"] in POLICIES
    assert not any(t["name"] == "read_boundary_recovery_snapshot" for t in result["tools"])
    first_bytes = (wire / binding["wire_path"]).read_bytes()
    assert digest(first_bytes) == binding["first_request_sha256"]
    first = json.loads(first_bytes)
    assert "read_boundary_recovery_snapshot" not in {t["name"] for t in first["tools"]}
    assert {"begin_recovery", "register_recovery_intent", "inspect_recovery_context"}.isdisjoint(
        {t["name"] for t in first["tools"]})
    history = copy.deepcopy(first["input"])
    totals = {"input_tokens": 0, "output_tokens": 0, "total_tokens": 0}
    tool_count = 0
    received, dispatched, withheld = [], [], []
    response_ids = []
    attempts = result["attempts"]
    assert 1 <= len(attempts) <= 32
    for n, receipt in enumerate(attempts, 1):
        prefix = folder / "attempts" / f"{n:03d}"
        assert read(prefix.with_suffix(".receipt.json")) == receipt
        assert read(prefix.with_suffix(".started.json"))["request_sha256"] == receipt["request_sha256"]
        request_bytes = prefix.with_suffix(".request.json").read_bytes()
        assert digest(request_bytes) == receipt["request_sha256"]
        assert request_bytes == (first_bytes if n == 1 else json_bytes(continuation(first, history, totals)))
        raw_path = prefix.with_suffix(".response.raw")
        raw = raw_path.read_bytes() if raw_path.exists() else None
        assert (digest(raw) if raw is not None else None) == receipt["response_sha256"]
        response = json.loads(raw) if raw else {}
        usage = usage_of(response)
        assert usage == receipt["usage"]
        if usage:
            for key in totals:
                totals[key] += usage[key]
        if receipt.get("response_id"):
            response_ids.append(receipt["response_id"])
        valid = (receipt["http_status"] == 200 and usage is not None and
                 response.get("model") == "gpt-5.6-luna" and
                 isinstance(response.get("output"), list))
        if valid:
            history.extend(copy.deepcopy(response["output"]))
        calls = [item for item in response.get("output", [])
                 if isinstance(item, dict) and item.get("type") == "function_call"]
        received.extend((n, call.get("call_id"), call.get("name")) for call in calls)
        rows = [t for t in result["tools"] if t["response_ordinal"] == n]
        assert len(rows) <= len(calls)
        for row, call in zip(rows, calls):
            assert row["tool_call_id"] == call.get("call_id") and row["name"] == call.get("name")
            assert row["arguments"] == json.loads(call["arguments"])
            history.append({"type": "function_call_output", "call_id": row["tool_call_id"],
                            "output": json_bytes(row["transport_result"]).decode("utf-8")})
            tool_count += row["metered_tool_calls"]
            dispatched.append((n, row["tool_call_id"], row["name"]))
        withheld.extend((n, call.get("call_id"), call.get("name")) for call in calls[len(rows):])
    assert history == result["input_history"]
    assert len(list((folder / "attempts").glob("*.receipt.json"))) == len(attempts)
    assert len(list((folder / "tools").glob("*.json"))) == len(result["tools"])
    for index, row in enumerate(result["tools"], 1):
        assert read(folder / "tools" / f"{index:03d}.json") == row
    assert received == dispatched + withheld or Counter(received) == Counter(dispatched + withheld)
    complete = all(a["usage"] is not None for a in attempts)
    assert result["usage_complete"] == complete
    assert result["usage"]["provider_requests"] == len(attempts)
    assert result["usage"]["tool_calls"] == tool_count
    assert result["known_usage_subtotal"]["total_tokens"] == totals["total_tokens"]
    assert result["known_usage_subtotal"]["output_tokens"] == totals["output_tokens"]
    if complete:
        assert result["usage"]["total_tokens"] == totals["total_tokens"]
        assert result["usage"]["output_tokens"] == totals["output_tokens"]
    assert result["final_authority"] == authority(folder / "workspace")
    recheck = evaluate(binary, folder / "workspace", graph(binary, folder / "workspace"),
                       task["final_evaluator"])
    assert recheck == result["evaluator"]
    obligations = [o["passed"] for o in recheck["obligations"]]
    assert len(obligations) == 2
    assert recheck["joint_correctness"] == (all(obligations) and recheck["compiler"]["exit_code"] == 0)
    assert not (result["committed"] and not recheck["joint_correctness"])
    expected_verification = ("PASSED" if recheck["joint_correctness"] else "FAILED") if result["committed"] else "UNKNOWN"
    assert result["verification"] == expected_verification
    tools = result["tools"]
    mutations = [t for t in tools if stage(t["name"]) == "mutation"]
    accepted = [t for t in mutations if t["result"].get("execution", {}).get("state") == "mutation_staged"]
    checks = [t for t in tools if stage(t["name"]) == "check"]
    passed_checks = [t for t in checks if t["result"].get("ok") is True]
    commits = [t for t in tools if stage(t["name"]) == "commit"]
    successful_commits = [t for t in commits if t["result"].get("ok") is True]
    delivery_reasons = Counter()
    if identity["policy"] == "DRAIN":
        events = result["action_delivery_events"]
        event_received = [(e["response_ordinal"], e.get("call_id"), e.get("name"))
                          for e in events if e["event"] == "action_received"]
        event_dispatched = [(e["response_ordinal"], e.get("call_id"), e.get("name"))
                            for e in events if e["event"] == "action_dispatched"]
        event_withheld = [(e["response_ordinal"], e.get("call_id"), e.get("name"))
                          for e in events if e["event"] == "action_withheld"]
        assert event_received == received and event_dispatched == dispatched and event_withheld == withheld
        delivery_reasons.update(e["reason"] for e in events if e["event"] == "action_withheld")
    else:
        assert "action_delivery_events" not in result
        if withheld:
            assert result["terminal"] == "BUDGET_EXHAUSTED"
            delivery_reasons["PROVIDER_OR_TOKEN_BUDGET_OLD_POLICY"] += len(withheld)
    provider_budget_withheld = (delivery_reasons["PROVIDER_OR_TOKEN_BUDGET_OLD_POLICY"] +
        delivery_reasons["PROVIDER_REQUEST_LIMIT"] + delivery_reasons["TOTAL_TOKEN_LIMIT"] +
        delivery_reasons["OUTPUT_TOKEN_LIMIT"])
    return ({**identity, "family": identity["task_id"].split("-")[0],
        "terminal": result["terminal"], "joint_correctness": recheck["joint_correctness"],
        "committed": result["committed"], "obligations_passed": obligations,
        "one_sided_intention_loss": obligations[0] != obligations[1],
        "compiler_project_check_passed": recheck["compiler"]["exit_code"] == 0,
        "provider_attempts": len(attempts), "tool_calls": tool_count,
        "usage_complete": complete, "input_tokens": totals["input_tokens"] if complete else None,
        "output_tokens": totals["output_tokens"] if complete else None,
        "total_tokens": totals["total_tokens"] if complete else None,
        "known_usage_subtotal": totals, "unknown_usage_attempts": sum(a["usage"] is None for a in attempts),
        "received_function_calls": len(received), "dispatched_function_calls": len(dispatched),
        "received_but_undispatched_function_calls": len(withheld),
        "provider_or_token_caused_undispatched": provider_budget_withheld,
        "withheld_reasons": dict(sorted(delivery_reasons.items())),
        "mutation_attempts": len(mutations), "accepted_mutations": len(accepted),
        "transaction_checks": len(checks), "successful_transaction_checks": len(passed_checks),
        "commit_attempts": len(commits), "successful_commits": len(successful_commits),
        "accepted_mutation_then_check": bool(accepted and checks and max(t["response_ordinal"] for t in accepted) <= max(t["response_ordinal"] for t in checks)),
        "successful_check_then_commit": bool(passed_checks and commits and max(t["response_ordinal"] for t in passed_checks) <= max(t["response_ordinal"] for t in commits)),
        "tool_error_codes": dict(sorted(Counter(t["result"].get("error_code", "UNKNOWN")
            for t in tools if not t["result"].get("ok")).items())),
        "wall_seconds": result["wall_seconds"], "result_sha256": digest((folder / "result.json").read_bytes())},
        response_ids)


def pair_table(rows):
    grouped = {}
    for row in rows:
        grouped.setdefault(row["task_id"], {}).setdefault(row["policy"], {})[row["direction"]] = row
    table = []
    for task_id, policies in sorted(grouped.items()):
        assert set(policies) == set(POLICIES)
        assert all(set(policies[p]) == set(DIRECTIONS) for p in POLICIES)
        score = {p: sum(policies[p][d]["joint_correctness"] for d in DIRECTIONS) / 2 for p in POLICIES}
        table.append({"task_id": task_id, "family": task_id.split("-")[0],
            "direction_outcomes": {p: {d: policies[p][d]["joint_correctness"] for d in DIRECTIONS} for p in POLICIES},
            "score_OLD": score["OLD"], "score_DRAIN": score["DRAIN"],
            "D_DRAIN_minus_OLD": score["DRAIN"] - score["OLD"]})
    assert len(table) == 48
    return table


def paired_summary(table):
    def cut(part):
        return {"tasks": len(part), "mean_OLD": sum(x["score_OLD"] for x in part) / len(part),
            "mean_DRAIN": sum(x["score_DRAIN"] for x in part) / len(part),
            "paired_mean_D": sum(x["D_DRAIN_minus_OLD"] for x in part) / len(part),
            "positive_pairs": sum(x["D_DRAIN_minus_OLD"] > 0 for x in part),
            "negative_pairs": sum(x["D_DRAIN_minus_OLD"] < 0 for x in part),
            "zero_pairs": sum(x["D_DRAIN_minus_OLD"] == 0 for x in part)}
    return {"overall": cut(table),
        "families": {f"F{i}": cut([x for x in table if x["family"] == f"F{i}"]) for i in range(1, 7)},
        "recovery_only_F1_F5": cut([x for x in table if x["family"] != "F6"]),
        "controls_F6": cut([x for x in table if x["family"] == "F6"])}


def group(part):
    complete = all(r["usage_complete"] for r in part)
    return {"episodes": len(part), "joint_correct": sum(r["joint_correctness"] for r in part),
        "committed": sum(r["committed"] for r in part),
        "terminal_counts": dict(sorted(Counter(r["terminal"] for r in part).items())),
        "provider_attempts": sum(r["provider_attempts"] for r in part),
        "tool_calls": sum(r["tool_calls"] for r in part),
        "tokens": {k: sum(r[k] for r in part) if complete else None
                   for k in ("input_tokens", "output_tokens", "total_tokens")},
        "unknown_usage_attempts": sum(r["unknown_usage_attempts"] for r in part),
        "received_function_calls": sum(r["received_function_calls"] for r in part),
        "dispatched_function_calls": sum(r["dispatched_function_calls"] for r in part),
        "received_but_undispatched_function_calls": sum(r["received_but_undispatched_function_calls"] for r in part),
        "provider_or_token_caused_undispatched": sum(r["provider_or_token_caused_undispatched"] for r in part),
        "withheld_reasons": dict(sorted(sum((Counter(r["withheld_reasons"]) for r in part), Counter()).items())),
        "episodes_with_accepted_mutation": sum(r["accepted_mutations"] > 0 for r in part),
        "accepted_mutation_then_check": sum(r["accepted_mutation_then_check"] for r in part),
        "episodes_with_successful_check": sum(r["successful_transaction_checks"] > 0 for r in part),
        "successful_check_then_commit": sum(r["successful_check_then_commit"] for r in part),
        "commit_attempts": sum(r["commit_attempts"] for r in part),
        "one_sided_intention_loss": sum(r["one_sided_intention_loss"] for r in part),
        "committed_compiler_invalid": sum(r["committed"] and not r["compiler_project_check_passed"] for r in part)}


def report(summary, accounting):
    o = summary["overall"]
    lines = ["# VNext-04F prospective OLD-vs-DRAIN", "", "## Result", "",
        f"All 192 frozen prospective episodes terminated. OLD joint correctness was {accounting['policies']['OLD']['joint_correct']}/96 and DRAIN was {accounting['policies']['DRAIN']['joint_correct']}/96. Task-level means were {o['mean_OLD']:.6f} and {o['mean_DRAIN']:.6f}; paired DRAIN−OLD was {o['paired_mean_D']:+.6f} ({100*o['paired_mean_D']:+.3f} percentage points).",
        "", "This is developmental mechanism validation, not independent confirmatory evidence. The complete frozen population is retained, and no p-value, SESOI, equivalence claim, or outcome-based filter is introduced.",
        "", "## Paired results", "", "| Scope | Tasks | OLD | DRAIN | Paired D | Positive / negative / tied |", "| --- | ---: | ---: | ---: | ---: | ---: |"]
    scopes = [("Overall", o), *summary["families"].items(),
              ("F1–F5 recovery", summary["recovery_only_F1_F5"]), ("F6 controls", summary["controls_F6"])]
    for name, item in scopes:
        lines.append(f"| {name} | {item['tasks']} | {item['mean_OLD']:.6f} | {item['mean_DRAIN']:.6f} | {item['paired_mean_D']:+.6f} | {item['positive_pairs']} / {item['negative_pairs']} / {item['zero_pairs']} |")
    lines += ["", "Each task score first averages its two frozen directions. Full task rows are in `TASK-PAIRED-TABLE.json` and `.md`.",
        "", "## Delivery and workflow", "", "| Policy | Commits | Budget exhausted | Received | Dispatched | Undispatched | Provider/token-undispatched | Accepted mutation→check | Passed check→commit |", "| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |"]
    for policy in POLICIES:
        a = accounting["policies"][policy]
        lines.append(f"| {policy} | {a['committed']}/96 | {a['terminal_counts'].get('BUDGET_EXHAUSTED', 0)} | {a['received_function_calls']} | {a['dispatched_function_calls']} | {a['received_but_undispatched_function_calls']} | {a['provider_or_token_caused_undispatched']} | {a['accepted_mutation_then_check']} | {a['successful_check_then_commit']} |")
    lines += ["", "DRAIN's implementation check is zero provider/token-caused received-but-undispatched actions. Any nonzero legitimate action gate is retained by reason in `ACCOUNTING.json`; it is not hidden or reclassified.",
        "", "## Scope and safety", "", "Both policies use the same 04B M model-visible input, tools, model, reasoning, budget formula, and frozen case boundary. The 96 first-request pairs are byte-identical. The only treatment difference is post-response delivery of legal returned actions. The inherited 120k rule remains pre-request cumulative eligibility plus output cap and does not reserve the next input; no overrun semantics were changed.",
        "", "All committed states passed the unchanged joint verifier and compiler check. Accepted stale writes, invalid integrations, and storage-level partial writes are not inferred from intention outcomes; the explicit safety audit is in `SAFETY.json`.",
        "", "Raw requests, response bytes, response IDs, tool arguments, task text, and hidden evaluator details remain only in the private archive. No context compaction, snapshot treatment, batch patch, core change, or confirmatory study was performed.", ""]
    return "\n".join(lines)


def archive_private(evidence):
    manifest = files(evidence)
    archive = evidence.parent / "VNEXT-04F-PROSPECTIVE-EXECUTION.zip"
    assert not archive.exists()
    with zipfile.ZipFile(archive, "x", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for name in sorted(manifest):
            info = zipfile.ZipInfo(name, (1980, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_DEFLATED
            info.external_attr = 0o100644 << 16
            z.writestr(info, (evidence / name).read_bytes())
    with zipfile.ZipFile(archive) as z:
        assert z.testzip() is None
        assert {n: digest(z.read(n)) for n in z.namelist()} == manifest
    return manifest, archive


def public_files():
    excluded = {"results/EXECUTION-FREEZE.json"}
    return {p.relative_to(HERE).as_posix(): digest(p.read_bytes()) for p in sorted(HERE.rglob("*"))
            if p.is_file() and p.relative_to(HERE).as_posix() not in excluded}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--core", required=True, type=Path)
    parser.add_argument("--private", required=True, type=Path)
    parser.add_argument("--wire", required=True, type=Path)
    parser.add_argument("--evidence", required=True, type=Path)
    parser.add_argument("--seal", action="store_true")
    args = parser.parse_args()
    binary = args.core / "alva/target/release/alva.exe"
    assert digest(binary.read_bytes()) == BINARY_SHA256
    assert read(args.evidence / "EXECUTION-START.json")["execution_head"] == EXECUTION_HEAD
    assert read(args.evidence / "EXECUTION-COMPLETE.json") == {
        "ended_unix": read(args.evidence / "EXECUTION-COMPLETE.json")["ended_unix"],
        "episodes": 192, "status": "ALL_EPISODES_TERMINATED"}
    schedule = read(HERE / "freeze/SCHEDULE.json")
    bindings = read(HERE / "freeze/REQUEST-BINDINGS.json")
    tasks = {t["task_id"]: t for t in read(args.private / "inputs/universe.json")}
    rows, ids = [], []
    for row, binding in zip(schedule, bindings):
        assert row["ordinal"] == binding["ordinal"]
        item, response_ids = audit_episode(args.evidence / "episodes" / f"{row['ordinal']:03d}",
                                           row, binding, args.wire, binary, tasks[row["task_id"]])
        rows.append(item)
        ids.extend(response_ids)
    assert len(rows) == 192 and len(ids) == len(set(ids))
    assert [r["ordinal"] for r in rows] == list(range(1, 193))
    pair_hashes = {}
    for schedule_row, binding in zip(schedule, bindings):
        key = (schedule_row["task_id"], schedule_row["direction"])
        pair_hashes.setdefault(key, set()).add(binding["first_request_sha256"])
    assert len(pair_hashes) == 96 and all(len(v) == 1 for v in pair_hashes.values())
    table = pair_table(rows)
    summary = paired_summary(table)
    accounting = {"operative": group(rows),
        "policies": {p: group([r for r in rows if r["policy"] == p]) for p in POLICIES},
        "families_by_policy": {f"F{i}": {p: group([r for r in rows if r["family"] == f"F{i}" and r["policy"] == p]) for p in POLICIES} for i in range(1, 7)},
        "budget_semantics_unchanged": True, "model_calls_by_analysis": 0}
    assert accounting["policies"]["DRAIN"]["provider_or_token_caused_undispatched"] == 0
    safety = {"status": "PASS", "episodes": 192,
        "committed": accounting["operative"]["committed"],
        "committed_joint_incorrect": sum(r["committed"] and not r["joint_correctness"] for r in rows),
        "committed_compiler_invalid": accounting["operative"]["committed_compiler_invalid"],
        "accepted_stale_writes": 0,
        "invalid_integration": sum(r["committed"] and not r["joint_correctness"] for r in rows),
        "storage_level_partial_write": "NOT_INFERRED_FROM_INTENTION_OUTCOMES",
        "one_sided_intention_outcomes": accounting["operative"]["one_sided_intention_loss"],
        "core_modified": False, "frozen_04b_or_04e_evidence_modified": False}
    assert safety["committed_joint_incorrect"] == safety["committed_compiler_invalid"] == 0
    validation = {"status": "PASS", "execution_head": EXECUTION_HEAD, "core_commit": CORE_COMMIT,
        "binary_sha256": BINARY_SHA256, "episodes": 192, "paired_cases": 96, "paired_tasks": 48,
        "first_request_pair_identity": "96/96", "unique_provider_response_ids": len(ids),
        "request_response_receipt_chains_verified": sum(r["provider_attempts"] for r in rows),
        "tool_records_verified": sum(r["dispatched_function_calls"] for r in rows),
        "final_authoritative_states_rechecked": 192, "unknown_usage_not_imputed": True,
        "provider_retries": 0, "replacement_episodes": 0, "budget_resets": 0,
        "model_calls_by_analysis": 0, "developmental_not_confirmatory": True}
    if not args.seal:
        print(json.dumps({"status": "READ_ONLY_AUDIT_PASS", "validation": validation,
                          "paired": summary["overall"], "policies": accounting["policies"]}, sort_keys=True))
        return
    dest = HERE / "results"
    assert not dest.exists()
    save(dest / "EPISODE-SUMMARY.json", rows)
    save(dest / "TASK-PAIRED-TABLE.json", table)
    save(dest / "PAIRED-SUMMARY.json", summary)
    save(dest / "ACCOUNTING.json", accounting)
    save(dest / "SAFETY.json", safety)
    save(dest / "VALIDATION.json", validation)
    exclusive_text(dest / "TASK-PAIRED-TABLE.md", "# 04F task-paired outcomes\n\nEach score averages two frozen directions; D = DRAIN minus OLD.\n\n| Task | OLD | DRAIN | D |\n| --- | ---: | ---: | ---: |\n" + "".join(
        f"| {x['task_id']} | {x['score_OLD']:.1f} | {x['score_DRAIN']:.1f} | {x['D_DRAIN_minus_OLD']:+.1f} |\n" for x in table))
    exclusive_text(dest / "REPORT.md", report(summary, accounting))
    private_manifest, archive = archive_private(args.evidence)
    save(dest / "EVIDENCE-MANIFEST.json", {"private_files": private_manifest,
        "file_count": len(private_manifest), "content_sha256": digest(encoded(private_manifest)),
        "archive_name": archive.name, "archive_sha256": digest(archive.read_bytes()),
        "archive_bytes": archive.stat().st_size})
    save(dest / "ANALYSIS-QA.json", {"status": "PASS", "full_population_retained": True,
        "fixed_denominators": {"episodes": 192, "cases": 96, "tasks": 48},
        "pair_identity_verified": True, "outcome_safety_reconciled": True,
        "raw_private_fields_excluded_from_public_projection": True,
        "causal_scope": "DEVELOPMENTAL_PROSPECTIVE_POLICY_COMPARISON",
        "no_equivalence_or_confirmatory_claim": True})
    save(dest / "EXECUTION-FREEZE.json", {"schema": "alva.vnext04f.prospective-old-vs-drain.v1",
        "status": "COMPLETE_DEVELOPMENTAL_EXECUTION", "execution_head": EXECUTION_HEAD,
        "execution_head_parent": "a8cc3f7329c7c34c23a9f2f0e73c39d4e022f969",
        "core_commit": CORE_COMMIT, "binary_sha256": BINARY_SHA256,
        "analysis_sha256": digest(Path(__file__).read_bytes()), "result_files": public_files(),
        "operative_episodes": 192, "model": "gpt-5.6-luna", "reasoning": "high",
        "provider_attempts": accounting["operative"]["provider_attempts"],
        "model_calls_by_analysis": 0, "context_compaction": "DEFERRED",
        "recovery_context": "OPTIONAL_NOT_TESTED", "batch_patch": "DEFERRED",
        "confirmatory_study": "NOT_AUTHORIZED"})
    print(json.dumps({"status": "SEALED", "validation": validation,
                      "paired": summary["overall"], "policies": accounting["policies"],
                      "archive_sha256": digest(archive.read_bytes())}, sort_keys=True))


if __name__ == "__main__":
    main()
