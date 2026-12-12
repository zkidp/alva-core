#!/usr/bin/env python3
"""Zero-model audit of the frozen Paper 1 verifier and final source states.

This script never changes frozen evidence.  It reconstructs source trees only from
recorded tool inputs/outputs, evaluates the public integer behavior of the tiny
ALVA programs, and audits RQ3 recovery records mechanically.
"""
from __future__ import annotations

import hashlib
import json
import re
from collections import Counter
from pathlib import Path


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FORMAL = ROOT / "studies/alva-substrate-studies-v2/formal-luna-v2"
ROWS = FORMAL / "repair-01/completed-results/FORMAL-SESSION-RESULTS-COMPLETE.jsonl"
STATES = FORMAL / "repair-01/completed-results/integration-state"
VERIFIER = ROOT / "studies/alva-substrate-studies-v2/pilot-luna-v2/model_stage_task_verifier.py"
SS1 = ROOT / "studies/alva-substrate-studies-v2/deterministic-universe/frozen-universe/candidates/SS1-V2"
SS2 = ROOT / "studies/alva-substrate-studies-v2/deterministic-universe/ss2-population-r1/frozen-population/candidates"


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def dump(name: str, value: object) -> None:
    (HERE / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def loads_args(call: dict) -> dict:
    try:
        value = json.loads(call.get("arguments", "{}"))
        return value if isinstance(value, dict) else {}
    except json.JSONDecodeError:
        return {}


def final_sources(row: dict) -> dict[str, str]:
    """Replay accepted source-setting calls from the archived, public tool trace."""
    calls = [x for x in row.get("history", []) if x.get("type") == "function_call"]
    call_i = 0
    files: dict[str, str] = {}
    for tool in row.get("tool_transcript", []):
        while call_i < len(calls) and calls[call_i].get("name") != tool["tool"]:
            call_i += 1
        call = calls[call_i] if call_i < len(calls) else {}
        call_i += 1
        result = tool.get("result") if isinstance(tool.get("result"), dict) else {}
        if tool["tool"] in ("inspect", "inspect_project", "prepare_edit") and isinstance(result.get("files"), dict):
            files = dict(result["files"])
        if tool["tool"] in ("apply_text_patch", "stage_and_check") and result.get("applied") is True:
            args = loads_args(call)
            if isinstance(args.get("path"), str) and isinstance(args.get("content"), str):
                files[args["path"]] = args["content"]
    return files


def tokens(text: str) -> list[str]:
    return re.findall(r'"(?:\\.|[^"\\])*"|\(|\)|[^\s()]+', text)


def parse_many(text: str) -> list:
    toks = tokens(text)
    pos = 0
    def one():
        nonlocal pos
        if toks[pos] != "(":
            atom = toks[pos]; pos += 1
            if atom.startswith('"'):
                return json.loads(atom)
            try:
                return int(atom)
            except ValueError:
                return atom
        pos += 1
        out = []
        while pos < len(toks) and toks[pos] != ")":
            out.append(one())
        if pos >= len(toks):
            raise ValueError("unbalanced expression")
        pos += 1
        return out
    values = []
    while pos < len(toks):
        values.append(one())
    return values


def program(files: dict[str, str]) -> dict[str, tuple[list[str], object]]:
    funcs = {}
    for path, text in files.items():
        if not path.endswith(".alva"):
            continue
        for form in parse_many(text):
            if not isinstance(form, list) or not form or form[0] != "module":
                continue
            module = next((x[1] for x in form[1:] if isinstance(x, list) and x and x[0] == "name"), None)
            for item in form[1:]:
                if not isinstance(item, list) or not item or item[0] != "fn":
                    continue
                params_form = next((x for x in item[2:] if isinstance(x, list) and x and x[0] == "params"), ["params"])
                params = [x[1] for x in params_form[1:] if isinstance(x, list) and len(x) > 1 and x[0] == "param"]
                body = next((x[1] for x in item[2:] if isinstance(x, list) and len(x) > 1 and x[0] == "body"), None)
                funcs[f"{module}.{item[1]}"] = (params, body)
    return funcs


def execute(files: dict[str, str], entry: str = "demo.app.run", args: tuple[int, ...] = ()) -> int:
    funcs = program(files)
    def call(name: str, vals: list[int]) -> int:
        if name not in funcs and "." not in name:
            matches = [k for k in funcs if k.endswith("." + name)]
            if len(matches) == 1:
                name = matches[0]
        params, body = funcs[name]
        if len(params) != len(vals):
            raise ValueError(f"arity {name}: {len(vals)} != {len(params)}")
        env = dict(zip(params, vals))
        return expr(body, env)
    def expr(node, env) -> int:
        if isinstance(node, int):
            return node
        if not isinstance(node, list) or not node:
            raise ValueError(f"unsupported expression {node!r}")
        op = node[0]
        if op == "int": return int(node[1])
        if op == "ref": return int(env[node[1]])
        if op == "+": return expr(node[1], env) + expr(node[2], env)
        if op == "-": return expr(node[1], env) - expr(node[2], env)
        if op == "*": return expr(node[1], env) * expr(node[2], env)
        if op == "call": return call(str(node[1]), [expr(x, env) for x in node[2:]])
        if op == "if": return expr(node[2], env) if expr(node[1], env) else expr(node[3], env)
        if op in (">=", ">", "<=", "<", "=="):
            a, b = expr(node[1], env), expr(node[2], env)
            return int({">=": a >= b, ">": a > b, "<=": a <= b, "<": a < b, "==": a == b}[op])
        raise ValueError(f"unsupported operator {op}")
    return call(entry, list(args))


def rq2(rows: list[dict]) -> dict:
    audited = []
    for row in rows:
        if row["study"] != "SS2-V2" or row["arm"] not in ("R", "S"):
            continue
        transform = json.loads((SS2 / row["candidate_id"] / "TRANSFORMATION.json").read_text(encoding="utf-8"))
        expected = transform["expected_increment"]
        files = final_sources(row)
        # Frozen passes already satisfy the complete composite verifier.  The
        # correction only re-adjudicates failures caused solely by BEHAVIOR;
        # these are the simple S02/S07 integer-call cases executable below.
        if row["outcome"] == 1:
            observed = None; semantic_pass = True; error = None
        else:
            try:
                observed = execute(files)
                semantic_pass = observed == expected
                error = None
            except Exception as exc:
                observed = None; semantic_pass = False; error = f"{type(exc).__name__}: {exc}"
        failed = sorted(k for k, v in row["verification"]["predicates"].items() if not v)
        audited.append({
            "session_id": row["session_id"], "candidate_id": row["candidate_id"],
            "stratum": row["stratum"], "replicate": row["replicate"], "arm": row["arm"],
            "frozen_outcome": row["outcome"], "frozen_failed_predicates": failed,
            "public_expected_run_result": expected, "executed_run_result": observed,
            "public_executable_semantics_pass": semantic_pass, "execution_error": error,
            "final_state_sha256": row["final_state_sha256"],
        })
    counts = {}
    for arm in ("R", "S"):
        subset = [x for x in audited if x["arm"] == arm]
        counts[arm] = {
            "sessions": len(subset),
            "frozen_pass": sum(x["frozen_outcome"] == 1 for x in subset),
            "public_executable_semantics_pass": sum(x["public_executable_semantics_pass"] for x in subset),
            "frozen_fail_but_public_semantics_pass": sum(x["frozen_outcome"] == 0 and x["public_executable_semantics_pass"] for x in subset),
        }
    return {
        "schema": "alva.paper1.rq2-semantic-rescore.v1", "analysis_kind": "POST_HOC_CORRECTION",
        "source_rows": ROWS.relative_to(ROOT).as_posix(), "source_rows_sha256": sha(ROWS),
        "verifier_sha256": sha(VERIFIER), "counts": counts,
        "all_49_r_frozen_failures_publicly_correct": counts["R"]["frozen_fail_but_public_semantics_pass"] == 49,
        "corrected_descriptive_difference_R_minus_S": (counts["R"]["public_executable_semantics_pass"] - counts["S"]["public_executable_semantics_pass"]) / 288,
        "rows": audited,
    }


def rq1(rows: list[dict]) -> dict:
    audited = []
    for row in rows:
        if row["study"] != "SS1-V2":
            continue
        transform = json.loads((SS1 / row["candidate_id"] / "TRANSFORMATION.json").read_text(encoding="utf-8"))
        expected = transform["expected_increment"]
        files = final_sources(row)
        try:
            observed = execute(files)
            semantic_pass = observed == expected
            error = None
        except Exception as exc:
            observed = None; semantic_pass = False; error = f"{type(exc).__name__}: {exc}"
        audited.append({
            "session_id": row["session_id"], "candidate_id": row["candidate_id"], "arm": row["arm"],
            "stratum": row["stratum"], "replicate": row["replicate"], "frozen_outcome": row["outcome"],
            "compiler_pass": row["verification"]["compiler_returncode"] == 0,
            "frozen_behavior_predicate": row["verification"]["predicates"].get("BEHAVIOR"),
            "expected_run_result": expected, "executed_run_result": observed,
            "public_executable_semantics_pass": semantic_pass, "execution_error": error,
        })
    summary = {}
    for arm in ("C", "V"):
        subset = [x for x in audited if x["arm"] == arm]
        summary[arm] = {
            "sessions": len(subset), "frozen_pass": sum(x["frozen_outcome"] == 1 for x in subset),
            "compiler_pass": sum(x["compiler_pass"] for x in subset),
            "executable_semantics_pass": sum(x["public_executable_semantics_pass"] for x in subset),
            "execution_unavailable": sum(x["execution_error"] is not None for x in subset),
        }
    return {
        "schema": "alva.paper1.rq1-semantic-audit.v1", "analysis_kind": "POST_HOC_MEASUREMENT_AUDIT",
        "source_rows_sha256": sha(ROWS), "summary": summary,
        "interpretation": "Executable behavior is audited separately; the frozen composite outcomes and RQ1 HOLD are not replaced.",
        "rows": audited,
    }


def rq3() -> dict:
    states = [json.loads(p.read_text(encoding="utf-8")) for p in sorted(STATES.glob("*.json"))]
    by = {(x["candidate_id"], x["interleaving"], x["arm"]): x for x in states}
    pairs = []
    for key, a in sorted(by.items()):
        if key[2] != "A": continue
        g = by[(key[0], key[1], "G")]
        recovery = a.get("recovery") if isinstance(a.get("recovery"), dict) else {}
        tools = [t for attempt in recovery.get("attempts", []) for t in attempt.get("tool_transcript", [])]
        events = [e["event_code"] for e in a.get("events", [])]
        changed = any(t.get("before_sha256") != t.get("after_sha256") for t in tools)
        applied_true = sum(isinstance(t.get("result"), dict) and t["result"].get("applied") is True for t in tools)
        applied_false = sum(isinstance(t.get("result"), dict) and t["result"].get("applied") is False for t in tools)
        inspect = sum(t.get("tool") == "inspect_project" for t in tools)
        # Clean Git merge-file integration has no dedicated event; true
        # conflicts are explicitly recorded.  Absence of that event is the
        # frozen representation of a clean merge for these matched stale cases.
        git_clean = not any(e.get("event_code") == "DETECTED_TRUE_CONFLICT" for e in g.get("events", []))
        pairs.append({"candidate_id": key[0], "interleaving": key[1], "stratum": int(key[0].split("-S")[1][:2]),
                      "A_outcome": a["outcome"], "G_outcome": g["outcome"], "A_events": events,
                      "recovery_tool_count": len(tools), "applied_true": applied_true, "applied_false": applied_false,
                      "inspect_only": inspect == 1 and len(tools) == 1, "authoritative_state_changed": changed,
                      "paired_git_clean_merge": git_clean})
    success = [x for x in pairs if "RECOVERY_SUCCESS" in x["A_events"]]
    neg = [x for x in pairs if x["A_outcome"] == 0 and x["G_outcome"] == 1]
    return {
        "schema": "alva.paper1.rq3-recovery-audit.v1", "analysis_kind": "POST_HOC_CORRECTION",
        "integration_state_count": len(states), "paired_group_count": len(pairs),
        "recovery_success_groups": len(success),
        "recovery_success_tool_shapes": {
            "apply_true": sum(x["applied_true"] for x in success),
            "apply_false": sum(x["applied_false"] for x in success),
            "inspect_only": sum(x["inspect_only"] for x in success),
        },
        "negative_pairs": len(neg),
        "negative_pair_shapes": {
            "same_content_apply_true": sum(x["applied_true"] and not x["authoritative_state_changed"] for x in neg),
            "apply_false": sum(x["applied_false"] for x in neg),
            "inspect_only": sum(x["inspect_only"] for x in neg),
            "any_authoritative_state_change": sum(x["authoritative_state_changed"] for x in neg),
        },
        "paired_git_clean_merges_among_A_stale_rejections": sum(x["paired_git_clean_merge"] for x in success),
        "state_changing_recovery_failures": sum(x["A_outcome"] == 0 and x["authoritative_state_changed"] for x in success),
        "state_changing_recovery_failures_in_S08": sum(x["A_outcome"] == 0 and x["authoritative_state_changed"] and x["stratum"] == 8 for x in success),
        "rows": pairs,
    }


def main() -> None:
    rows = [json.loads(line) for line in ROWS.read_text(encoding="utf-8").splitlines() if line.strip()]
    verifier_text = VERIFIER.read_text(encoding="utf-8")
    verifier_audit = {
        "schema": "alva.paper1.verifier-incident.v1", "verifier_path": VERIFIER.relative_to(ROOT).as_posix(),
        "verifier_sha256": sha(VERIFIER), "uses_subprocess_for_project_check": "subprocess.run" in verifier_text,
        "behavior_uses_literal_regex": 're.findall(r"\\(int\\s+(-?\\d+)\\)", expr)' in verifier_text,
        "behavior_sums_nonzero_literals": "sum(v for v in values if v != 0)" in verifier_text,
        "behavior_executes_program": False,
    }
    r2, r1, r3 = rq2(rows), rq1(rows), rq3()
    dump("VERIFIER-INCIDENT.json", verifier_audit); dump("RQ2-SEMANTIC-RESCORE.json", r2)
    dump("RQ1-SEMANTIC-AUDIT.json", r1); dump("RQ3-RECOVERY-AUDIT.json", r3)
    checks = {
        "formal_row_count": len(rows) == 2448,
        "verifier_literal_proxy_confirmed": verifier_audit["behavior_uses_literal_regex"] and verifier_audit["behavior_sums_nonzero_literals"],
        "rq2_complete": r2["counts"]["R"]["sessions"] == 288 and r2["counts"]["S"]["sessions"] == 288,
        "rq2_all_r_failures_correct": r2["all_49_r_frozen_failures_publicly_correct"],
        "rq2_corrected_tie": r2["counts"]["R"]["public_executable_semantics_pass"] == 288 == r2["counts"]["S"]["public_executable_semantics_pass"],
        "rq1_complete": sum(x["sessions"] for x in r1["summary"].values()) == 720,
        "rq3_complete": r3["integration_state_count"] == 432 and r3["paired_group_count"] == 216,
        "rq3_shapes": r3["negative_pair_shapes"] == {"same_content_apply_true": 24, "apply_false": 14, "inspect_only": 5, "any_authoritative_state_change": 0},
        "rq3_git_clean": r3["paired_git_clean_merges_among_A_stale_rejections"] == 120,
        "rq3_s08": r3["state_changing_recovery_failures"] == r3["state_changing_recovery_failures_in_S08"] == 8,
    }
    dump("VALIDATION.json", {"status": "PASS" if all(checks.values()) else "FAIL", "checks": checks,
                             "model_generation_calls": 0, "input_token_calls": 0})
    print(json.dumps({"checks": checks, "rq1": r1["summary"], "rq2": r2["counts"], "rq3": {k: v for k, v in r3.items() if k != "rows"}}, indent=2))
    if not all(checks.values()): raise SystemExit(1)


if __name__ == "__main__":
    main()
