#!/usr/bin/env python3
"""Extract per-run coding evidence from agent sessions (blinded-packet input).

Reads a run root + metas, emits one case-evidence record per run. The output
is the INPUT to blind_cases.py. Nothing in this step knows about blinding.

Usage:
  python3 extract_cases.py --sessions DIR --metas DIR --out FILE

DIR layout (FORMAL-72):
  sessions/<task>/{on,off}/run-{1,2,3}/session.jsonl
  metas/<task>/{on,off}/run-{1,2,3}/meta.json

DIR layout (CONFIRMATORY-01, host):
  sessions=<execution root>/{task}/{arm}/run-{NN}/session.jsonl
  metas=<RUNLOG.json path>
"""
import argparse, glob, hashlib, json, os, re, sys

TOOL_CAT = [
    ("INSPECT", ["inspect_", "list_", "describe_", "preview_semantic_diff", "capabilities", "view"]),
    ("CONSTRUCT", ["create_", "construct_", "make_"]),
    ("MUTATE", ["replace_", "set_field", "delete_", "move_", "insert_", "update_", "rename_", "add_"]),
    ("CHECK", ["check_transaction", "project check", " check", "check"]),
    ("COMMIT", ["commit_transaction", "commit"]),
    ("ABORT", ["abort_transaction", "abort", "rollback"]),
]

AEP_RE = re.compile(r"aep\.py --port \d+ ([A-Za-z_][A-Za-z0-9_]*)(?: |$)")
DIAG_RE = re.compile(r"E_[A-Z0-9_]{3,}")


def cat_of(command):
    return "TASK.md" in command and "cat" in command


def tool_category(command):
    m = AEP_RE.search(command)
    if m:
        tool = m.group(1)
        for cat, keys in TOOL_CAT:
            if any(k in tool for k in keys):
                return cat, tool
        return "OTHER", tool
    if "alva project check" in command or "alva check" in command:
        return "CHECK", "alva-check"
    return None, None


def clip(s, n=4000):
    if s is None:
        return ""
    s = re.sub(r"\x1b\[[0-9;]*m", "", s)
    return s[:n]


def read_session(path):
    items = []
    with open(path, encoding="utf-8", errors="replace") as f:
        for ln, line in enumerate(f, 1):
            if ln <= 8:
                continue
            if not line.strip():
                continue
            try:
                obj = json.loads(line)
            except Exception:
                continue
            if obj.get("type") in ("item.started", "item.completed"):
                it = obj.get("item") or {}
                items.append(it)
    return items


def extract_one(session_path, meta):
    items = read_session(session_path)
    task_text = ""
    trajectory = []
    diagnostics = {}
    check_outputs = []
    mutation_items = []
    commit_outputs = []
    for it in items:
        cmd = it.get("command") or ""
        out = it.get("aggregated_output") or ""
        if cat_of(cmd) and not task_text:
            task_text = clip(out, 6000)
        cat, tool = tool_category(cmd)
        if cat:
            trajectory.append(cat)
        for d in DIAG_RE.findall(out + cmd):
            diagnostics[d] = diagnostics.get(d, 0) + 1
        if cat == "CHECK" and out.strip():
            check_outputs.append(clip(out, 2500))
        if cat == "MUTATE":
            mutation_items.append({"cmd": clip(cmd, 300), "out": clip(out, 900)})
        if cat == "COMMIT":
            commit_outputs.append(clip(out, 1200))
    # final-state evidence: last check + last commit outputs
    final_evidence = {
        "last_check_output": check_outputs[-1] if check_outputs else "",
        "last_commit_output": commit_outputs[-1] if commit_outputs else "",
        "last_mutations": mutation_items[-6:],
    }
    traj_counts = {}
    for c in trajectory:
        traj_counts[c] = traj_counts.get(c, 0) + 1
    return {
        "task_text": task_text,
        "verifier_outcome": meta.get("hidden_verifier"),
        "build_ok": meta.get("build_ok"),
        "timeout": bool(meta.get("timeout")),
        "diagnostics": diagnostics,
        "trajectory_counts": traj_counts,
        "trajectory_first_last": [trajectory[0], trajectory[-1]] if trajectory else [],
        "n_items": len(items),
        "final_evidence": final_evidence,
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--sessions", required=True)
    ap.add_argument("--metas", required=True)
    ap.add_argument("--out", required=True)
    ap.add_argument("--stage", required=True)
    args = ap.parse_args()
    out = {}
    if args.metas.endswith(".json") and os.path.isfile(args.metas):
        runlog = json.load(open(args.metas))
        for r in runlog:
            rid = r["run_id"]
            sess = r.get("session")
            if not sess or not os.path.isfile(sess):
                continue
            out[rid] = extract_one(sess, r)
            out[rid]["run_meta"] = {
                "stage": args.stage, "task": r.get("task"), "arm": r.get("arm"), "rep": r.get("rep"),
            }
    else:
        for mf in sorted(glob.glob(os.path.join(args.metas, "*", "*", "run-*", "meta.json"))):
            meta = json.load(open(mf))
            sid = os.path.join(args.sessions, meta["task"], meta["arm"].lower(),
                               "run-%s" % meta["run"], "session.jsonl")
            if not os.path.isfile(sid):
                sid = os.path.join(args.sessions, meta["task"], meta["arm"].lower(),
                                   "run-%s" % meta["run"], "session.jsonl")
            if not os.path.isfile(sid):
                continue
            rid = "%s-r%s-%s" % (meta["task"], meta["run"], meta["arm"].upper())
            out[rid] = extract_one(sid, meta)
            out[rid]["run_meta"] = {
                "stage": args.stage, "task": meta["task"], "arm": meta["arm"], "rep": meta["run"],
            }
    json.dump(out, open(args.out, "w"), indent=1, sort_keys=True)
    print("extracted", len(out), "cases (stage=%s) -> %s" % (args.stage, args.out))


if __name__ == "__main__":
    main()
