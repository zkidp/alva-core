"""A11 concordance-corrected sensitivity evaluation (replay + text checks)."""
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ALVA = "$HOME/e4-interface-architecture/alva-e4-linux"
RUN = Path("$HOME/e4-interface-architecture/formal/e4r-run-01")
AUTHORING = Path(
    "$HOME/e4-interface-architecture/task-inputs-e4r/tasks/authoring/A11")
OUT = Path("$HOME/e4-interface-architecture/formal/e4r-freeze")


def project_check(workspace):
    p = subprocess.run(
        [ALVA, "project", "check", str(workspace / "alva.toml")],
        stdout=subprocess.PIPE, stderr=subprocess.PIPE,
        universal_newlines=True, timeout=120)
    return p.returncode == 0, (p.stdout + p.stderr)[-300:]


def fn_block(text, name):
    m = re.search(rf"\(fn {re.escape(name)}\b", text)
    if not m:
        return None
    start = m.start()
    depth, i = 0, start
    while i < len(text):
        if text[i] == "(":
            depth += 1
        elif text[i] == ")":
            depth -= 1
            if depth == 0:
                return text[start:i + 1]
        i += 1
    return text[start:]


def text_checks(workspace):
    core = (workspace / "src" / "core.alva").read_text(encoding="utf-8")
    svc = (workspace / "src" / "svc.alva").read_text(encoding="utf-8")
    reasons = []
    ok = True

    if "timeout" not in core:
        ok = False
        reasons.append("core.alva lacks timeout entirely")
    if not re.search(r"\(field timeout \(prim i64\)\)", core):
        ok = False
        reasons.append("Request record lacks (field timeout (prim i64))")
    new_request = fn_block(core, "new_request")
    if new_request is None:
        ok = False
        reasons.append("core.new_request missing")
    elif not re.search(r"\(timeout\b", new_request):
        ok = False
        reasons.append("core.new_request does not initialize a timeout field")
    for consumer in ("consume1", "consume2"):
        block = fn_block(svc, consumer)
        if block is None:
            ok = False
            reasons.append(f"svc.{consumer} missing")
            continue
        if '"timeout"' not in block:
            ok = False
            reasons.append(f"svc.{consumer} does not read field timeout")
        if "(call len" in block:
            ok = False
            reasons.append(f"svc.{consumer} still calls len")
    return ok, reasons


def evaluate_workspace(workspace):
    valid, check_out = project_check(workspace)
    if not valid:
        return {"ok": False, "reason": "PROJECT_CHECK_FAIL",
                "detail": check_out}
    ok, reasons = text_checks(workspace)
    return {"ok": ok, "reason": "PASS" if ok else "TEXT_CHECK_FAIL",
            "detail": "; ".join(reasons) if reasons else ""}


def replay_text_cell(rec):
    """Final text state from the last full write per source file."""
    finals = {}
    written = set()
    for entry in rec["trajectory"]:
        if entry["tool"] != "write_file":
            continue
        path = (entry.get("args") or {}).get("path")
        content = (entry.get("args") or {}).get("content")
        if path and content is not None:
            finals[path] = content
            written.add(path)
    if set(finals) != {"src/core.alva", "src/svc.alva"}:
        return None, sorted(written)
    return finals, sorted(written)


def main():
    cells = []
    for path in sorted((RUN / "cells").glob("A11-*.json")):
        cells.append(json.loads(path.read_text(encoding="utf-8")))

    results = {}
    for rec in sorted(cells, key=lambda r: r["cell_id"]):
        cell_id = rec["cell_id"]
        arm = cell_id.split("-")[1]
        if arm == "FULL_ALVA":
            results[cell_id] = {
                "ok": False,
                "reason": "FINAL_STATE_NOT_READY (no committed state)",
                "detail": rec["termination"],
            }
            continue
        finals, written = replay_text_cell(rec)
        if finals is None:
            results[cell_id] = {
                "ok": False,
                "reason": "REPLAY_INCOMPLETE",
                "detail": f"written={written}",
            }
            continue
        with tempfile.TemporaryDirectory(prefix="a11-replay-") as tmp:
            ws = Path(tmp) / "workspace"
            shutil.copytree(AUTHORING / "fixture", ws)
            for path, content in finals.items():
                (ws / path).write_text(content, encoding="utf-8")
            results[cell_id] = evaluate_workspace(ws)

    # sanity: canonical solution + wrong variants under corrected semantics
    sanity = {}
    for label, rel in (("reference", "solutions/text"),
                       ("wrong_w1", "wrong/w1"),
                       ("wrong_w2", "wrong/w2")):
        with tempfile.TemporaryDirectory(prefix=f"a11-{label}-") as tmp:
            ws = Path(tmp) / "workspace"
            shutil.copytree(AUTHORING / rel, ws)
            sanity[label] = evaluate_workspace(ws)

    summary = {
        "text_family_pass": sum(
            1 for cid, r in results.items()
            if "FULL" not in cid and r["ok"]),
        "text_family_total": sum(
            1 for cid in results if "FULL" not in cid),
        "full_family_pass": sum(
            1 for cid, r in results.items()
            if "FULL" in cid and r["ok"]),
        "full_family_total": sum(
            1 for cid in results if "FULL" in cid),
    }
    document = {
        "label": "A11 concordance-corrected sensitivity (REPAIR-02)",
        "results": results,
        "summary": summary,
        "sanity": sanity,
        "sanity_expected": {
            "reference": True,
            "wrong_w1": False,
            "wrong_w2": False,
        },
    }
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "A11-SENSITIVITY-EVAL.json").write_text(
        json.dumps(document, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps({"summary": summary, "sanity": sanity}, indent=2))
    for cid, r in results.items():
        print(cid, r["ok"], r["reason"])
    return 0


if __name__ == "__main__":
    sys.exit(main())
