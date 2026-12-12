#!/usr/bin/env python3
"""Extract per-run mechanism features for the RFC-0006 8-run diagnostic.

Input root (host): /home/ubuntu/replay/heldout-rfc0006/diagnostic
Output: /home/ubuntu/replay/heldout-rfc0006/mechanism_dataset.json + .csv

Rules (frozen with the diagnostic):
- only REAL completed command executions (`item.command` containing
  `aep.py --port <p> <tool>`) count as AEP calls; docs text / agent speech /
  `strings` output never count as construction calls;
- ONLY `item.completed` events are counted: the thread log emits one
  `item.started` + one `item.completed` per command, so counting both would
  double every op/construction/probe counter and treat every started event's
  empty output as a construction failure (observed artifact in the first
  dataset pass; fixed 2026-08-17 by re-parsing the raw JSONL, no re-run);
- RFC-0006 construction error codes are counted ONLY from the aggregated
  output of aep.py commands (never from `strings` / `cat AEP_TOOLS.md`);
- "ok":true in a construct command's protocol response = successful
  construction (protocol-response-based, not inferred from text);
- recovery conversion = a failed construct (E_AEP_CONSTRUCTION_*) followed by
  a successful construct;
- unsupported_construction_kind = construct commands whose protocol response
  contains E_AEP_CONSTRUCTION_UNKNOWN_KIND (kind parsed from the command).
"""
import glob, json, os, re, sys

TOOLS = [
    "inspect_project", "inspect_module", "inspect_function", "inspect_entity",
    "inspect_body", "inspect_test", "list_candidates", "preview_semantic_diff",
    "resolve_entity", "applicable_operations", "describe_operation",
    "describe_construction", "construct_expression",
    "describe_capability", "list_capabilities",
    "begin_transaction", "check_transaction", "commit_transaction",
    "abort_transaction",
    "create_literal", "create_reference", "create_call", "create_binding",
    "create_block", "create_if", "create_binary", "create_query",
    "append_step", "replace_expression", "add_function", "change_field",
    "rename_entity", "add_field", "add_record_field", "add_param",
    "add_call_arg", "set_effect", "add_cap", "update_record_fields",
    "inspect_change_impact", "inspect_schema_gaps",
]

ERR = ["E_AEP_UNKNOWN_TOOL", "E_AEP_ENTITY_NOT_FOUND", "E_AEP_AMBIGUOUS_ENTITY",
       "E_AEP_NO_TRANSACTION", "E_AEP_STALE_REVISION", "E_AEP_SCHEMA",
       "E_AEP_CYCLE", "E_AEP_BAD_REQUEST", "E_AEP_OP",
       "E_AEP_CONSTRUCTION_INCOMPLETE", "E_AEP_CONSTRUCTION_TYPE_MISMATCH",
       "E_AEP_CONSTRUCTION_UNKNOWN_KIND", "E_AEP_CONSTRUCTION_NO_SOURCE",
       "E_AEP_CONSTRUCTION_ATOMIC_FAILED"]

CONSTRUCTION_ERRS = [
    "E_AEP_CONSTRUCTION_INCOMPLETE", "E_AEP_CONSTRUCTION_TYPE_MISMATCH",
    "E_AEP_CONSTRUCTION_UNKNOWN_KIND", "E_AEP_CONSTRUCTION_NO_SOURCE",
    "E_AEP_CONSTRUCTION_ATOMIC_FAILED",
]

MUTATION_OPS = (
    "create_literal", "create_reference", "create_call", "create_binding",
    "create_block", "create_if", "create_binary", "create_query",
    "construct_expression", "append_step", "replace_expression",
    "add_function", "change_field", "rename_entity", "add_field",
    "add_record_field", "add_param", "add_call_arg", "set_effect",
    "add_cap", "update_record_fields",
)

OK_RE = re.compile(r'"ok"\s*:\s*true')


def tool_name(cmd):
    m = re.search(r"aep\.py --port \d+ (\S+)", cmd)
    return m.group(1) if m else None


def find_tokens(obj, acc):
    if isinstance(obj, dict):
        for k, v in obj.items():
            if k in ("total_tokens", "input_tokens", "output_tokens", "prompt_tokens",
                     "completion_tokens"):
                if isinstance(v, (int, float)):
                    acc[k] = int(v)
            find_tokens(v, acc)
    elif isinstance(obj, list):
        for v in obj:
            find_tokens(v, acc)


def extract(session_path):
    feat = {t: 0 for t in TOOLS}
    err = {e: 0 for e in ERR}
    constr_err = {e: 0 for e in CONSTRUCTION_ERRS}
    commits = aborts = checks = 0
    probes = 0
    probe_kinds = []
    air_touches = 0
    first_mutation = None
    first_successful_mutation = None
    first_commit = None
    op_index = 0
    ops = 0
    constructability_unknown = 0
    construction_calls = 0
    construction_success = 0
    construction_fail = 0
    unsupported_kind = {}
    recovery_conversion = 0
    construct_failed_pending = False
    aep_response_bytes = 0
    agent_turns = 0
    token_acc = {}
    # RFC-0007 endpoints
    operand_opportunities = 0
    operand_fail = {e: 0 for e in (
        "E_AEP_OPERAND_NOT_FOUND", "E_AEP_OPERAND_STALE",
        "E_AEP_OPERAND_AMBIGUOUS", "E_AEP_OPERAND_TYPE_MISMATCH")}
    semantic_handle_offered = 0
    semantic_handle_used = 0
    handle_resolution_success = 0
    retry_handles = {}
    if not os.path.exists(session_path):
        return None
    for line in open(session_path, encoding="utf-8", errors="replace"):
        line = line.strip()
        if not line:
            continue
        try:
            ev = json.loads(line)
        except Exception:
            continue
        if isinstance(ev, dict):
            if ev.get("type") == "turn.started":
                agent_turns += 1
            find_tokens(ev, token_acc)
        # count ONLY completed command executions (see module docstring).
        if ev.get("type") != "item.completed":
            continue
        cmd = (ev.get("item") or {}).get("command", "") if isinstance(ev, dict) else ""
        agg = (ev.get("item") or {}).get("aggregated_output", "") if isinstance(ev, dict) else ""
        if "aep.py --port" in cmd:
            ops += 1
            tn = tool_name(cmd)
            if tn in feat:
                feat[tn] += 1
            aep_response_bytes += len(agg.encode("utf-8", "replace"))
            if "commit_transaction" in cmd:
                commits += 1
                if first_commit is None and "ok" in agg:
                    first_commit = op_index
            if "abort_transaction" in cmd:
                aborts += 1
            if "check_transaction" in cmd:
                checks += 1
            if tn in MUTATION_OPS:
                if first_mutation is None:
                    first_mutation = op_index
                if OK_RE.search(agg) and first_successful_mutation is None:
                    first_successful_mutation = op_index
            # RFC-0006 construction events (strict: protocol response only)
            if tn == "construct_expression":
                construction_calls += 1
                operand_opportunities += 1
                if '"symbol"' in cmd:
                    semantic_handle_used += 1
                    if OK_RE.search(agg):
                        handle_resolution_success += 1
                if OK_RE.search(agg):
                    construction_success += 1
                    if construct_failed_pending:
                        recovery_conversion += 1
                    construct_failed_pending = False
                else:
                    construction_fail += 1
                    hit = False
                    for e in CONSTRUCTION_ERRS:
                        if e in agg:
                            constr_err[e] += 1
                            hit = True
                    if hit:
                        construct_failed_pending = True
            if tn == "replace_expression":
                operand_opportunities += 1
                if '"symbol"' in cmd:
                    semantic_handle_used += 1
                    if OK_RE.search(agg):
                        handle_resolution_success += 1
            if tn in ("construct_expression", "replace_expression"):
                for e in operand_fail:
                    if e in agg:
                        operand_fail[e] += 1
                if "E_AEP_ENTITY_NOT_FOUND" in agg:
                    m = re.search(r"(?:parent|child|value)=(\S+)", cmd)
                    if m:
                        h = m.group(1)
                        retry_handles[h] = retry_handles.get(h, 0) + 1
            if "E_AEP_CONSTRUCTION_UNKNOWN_KIND" in agg:
                km = re.search(r"construct_expression kind=(\S+)", cmd)
                kind = km.group(1) if km else "?"
                unsupported_kind[kind] = unsupported_kind.get(kind, 0) + 1
            if tn == "describe_construction" and "E_AEP_CONSTRUCTION_UNKNOWN_KIND" in agg:
                km = re.search(r"describe_construction kind=(\S+)", cmd)
                kind = km.group(1) if km else "?"
                unsupported_kind[kind] = unsupported_kind.get(kind, 0) + 1
            if tn == "describe_construction" and "semantic_handle" in agg:
                semantic_handle_offered += 1
            # constructability: agent guesses a create_* tool that does not exist
            if tn and tn.startswith("create_") and tn not in feat:
                constructability_unknown += 1
            if tn in ("create_fold", "create_ok", "create_err", "create_record",
                      "create_match", "create_veclit", "create_field",
                      "create_foreach", "create_try", "create_result",
                      "create_raise", "create_unwrap", "create_range",
                      "create_accumulator"):
                constructability_unknown += 1
            # general error codes from aep.py responses only (FORMAL-72 parity
            # for non-construction codes)
            for e in ERR:
                err[e] += agg.count(e)
        low = (cmd + agg).lower()
        for probe in ("strings ", "objdump", "xxd", "dd if=", "grep -a",
                      "target/debug/", ".rs", "readelf", "hexdump"):
            if probe in low:
                probes += 1
                probe_kinds.append(probe.strip())
        if "alva-air" in cmd and not ("inspect" in cmd or "aep.py" in cmd):
            air_touches += 1
        op_index += 1
    construction_fail_total = construction_calls - construction_success
    repeated_operand_retry = sum(
        (n - 1) for n in retry_handles.values() if n >= 2)
    return {
        "tool_calls": feat, "errors": err,
        "commits": commits, "aborts": aborts, "checks": checks,
        "ops": ops, "first_mutation_op_index": first_mutation,
        "first_successful_mutation_op_index": first_successful_mutation,
        "first_commit_op_index": first_commit,
        "probe_count": probes, "probe_kinds": sorted(set(probe_kinds)),
        "air_touches": air_touches,
        "constructability_unknown_create": constructability_unknown,
        "construction_calls": construction_calls,
        "construction_success": construction_success,
        "construction_fail": construction_fail_total,
        "construction_success_rate": (
            round(construction_success / construction_calls, 4)
            if construction_calls else None),
        "construction_errors": constr_err,
        "unsupported_construction_kind": unsupported_kind,
        "recovery_conversion": recovery_conversion,
        "recovery_conversion_rate": (
            round(recovery_conversion / construction_fail_total, 4)
            if construction_fail_total else None),
        "agent_turns": agent_turns,
        "aep_response_bytes": aep_response_bytes,
        "tokens": token_acc,
        "operand_grounding_opportunities": operand_opportunities,
        "operand_grounding_failures": operand_fail,
        "semantic_handle_offered": semantic_handle_offered,
        "semantic_handle_used": semantic_handle_used,
        "handle_resolution_success": handle_resolution_success,
        "repeated_operand_retry": repeated_operand_retry,
    }


def extract_runs(meta_files, out_prefix):
    out = {}
    for f in sorted(meta_files):
        m = json.load(open(f))
        if m.get("qualification_status") != "VALID":
            continue
        t = m["task"]
        rep = m.get("rep", m.get("run"))
        run_id = m.get("run_id", f"D-{t}-{rep}")
        d = os.path.dirname(f)
        sess = os.path.join(d, "session.jsonl")
        feats = extract(sess)
        if feats is None:
            continue
        feats["meta"] = {
            "run_id": run_id,
            "task": m.get("task"),
            "rep": m.get("rep"),
            "status": m.get("qualification_status"),
            "hidden_verifier": m.get("hidden_verifier"),
            "build_ok": m.get("build_ok"),
            "wall_clock_s": m.get("wall_clock_s"),
            "agent_exit": str(m.get("agent_exit")),
            "harness_version": m.get("harness_version"),
            "final_air_hash": m.get("final_air_hash"),
        }
        out[run_id] = feats
    with open(out_prefix + ".json", "w", encoding="utf-8") as fh:
        json.dump(out, fh, indent=1, ensure_ascii=False)
    import csv
    with open(out_prefix + ".csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["run_id", "task", "rep", "hidden", "build_ok", "wall_s",
                    "ops", "commits", "aborts", "checks",
                    "describe_construction", "construct_expression",
                    "construction_success", "construction_fail",
                    "construction_success_rate", "recovery_conversion",
                    "recovery_conversion_rate",
                    "unknown_tool", "entity_not_found",
                    "construction_incomplete", "construction_type_mismatch",
                    "construction_unknown_kind", "unsupported_kind_total",
                    "probe", "constructability_unknown_create",
                    "first_mutation_op", "first_successful_mutation_op",
                    "first_commit_op",
                    "operand_opportunities", "operand_not_found",
                    "operand_stale", "operand_ambiguous",
                    "operand_type_mismatch", "handles_offered",
                    "handles_used", "handle_resolution_success",
                    "repeated_operand_retry"])
        for run_id, fe in sorted(out.items()):
            tc, er = fe["tool_calls"], fe["errors"]
            ce = fe["construction_errors"]
            unk = fe["unsupported_construction_kind"]
            of = fe["operand_grounding_failures"]
            w.writerow([
                run_id, fe["meta"]["task"], fe["meta"]["rep"],
                fe["meta"]["hidden_verifier"],
                fe["meta"]["build_ok"], fe["meta"]["wall_clock_s"],
                fe["ops"], fe["commits"], fe["aborts"], fe["checks"],
                tc.get("describe_construction", 0),
                tc.get("construct_expression", 0),
                fe["construction_success"], fe["construction_fail"],
                fe["construction_success_rate"], fe["recovery_conversion"],
                fe["recovery_conversion_rate"],
                er.get("E_AEP_UNKNOWN_TOOL", 0),
                er.get("E_AEP_ENTITY_NOT_FOUND", 0),
                ce.get("E_AEP_CONSTRUCTION_INCOMPLETE", 0),
                ce.get("E_AEP_CONSTRUCTION_TYPE_MISMATCH", 0),
                ce.get("E_AEP_CONSTRUCTION_UNKNOWN_KIND", 0),
                sum(unk.values()),
                fe["probe_count"], fe["constructability_unknown_create"],
                fe["first_mutation_op_index"],
                fe["first_successful_mutation_op_index"],
                fe["first_commit_op_index"],
                fe["operand_grounding_opportunities"],
                of.get("E_AEP_OPERAND_NOT_FOUND", 0),
                of.get("E_AEP_OPERAND_STALE", 0),
                of.get("E_AEP_OPERAND_AMBIGUOUS", 0),
                of.get("E_AEP_OPERAND_TYPE_MISMATCH", 0),
                fe["semantic_handle_offered"],
                fe["semantic_handle_used"],
                fe["handle_resolution_success"],
                fe["repeated_operand_retry"],
            ])
    print("runs extracted:", len(out))
    return out


def main():
    os.makedirs("/home/ubuntu/replay/heldout-rfc0006", exist_ok=True)
    extract_runs(
        glob.glob(
            "/home/ubuntu/replay/heldout-rfc0006/diagnostic/*/intervention/run-*/meta.json"),
        "/home/ubuntu/replay/heldout-rfc0006/mechanism_dataset",
    )
    extract_runs(
        glob.glob(
            "/home/ubuntu/replay/heldout-rfc0007/diagnostic/*/intervention/run-*/meta.json"),
        "/home/ubuntu/replay/heldout-rfc0007/mechanism_dataset",
    )
    extract_runs(
        glob.glob(
            "/home/ubuntu/replay/heldout-capability-catalog/diagnostic/*/intervention/run-*/meta.json"),
        "/home/ubuntu/replay/heldout-capability-catalog/mechanism_dataset",
    )
    # task-matched baseline re-extracted from raw FORMAL-72 sessions with the
    # SAME completed-only logic, so RFC-0006 vs RFC-0005 comparisons share one
    # counting contract.
    baseline_metas = []
    for task in ("h05", "h10", "h11", "h12"):
        baseline_metas.extend(glob.glob(
            f"/home/ubuntu/replay/heldout-formal/formal/{task}/on/run-*/meta.json"))
    extract_runs(baseline_metas,
                 "/home/ubuntu/replay/heldout-rfc0006/rfc0005_baseline_completed")


if __name__ == "__main__":
    main()
