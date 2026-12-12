#!/usr/bin/env python3
"""E5 static task feature extractor (outcome-blind).

Reads only task statement / obligations / fixture / operative reference /
affordance application record / membership metadata. No outcome source is
opened; an in-code guard enforces this.
"""
from __future__ import annotations

import csv
import difflib
import json
import re
from pathlib import Path

REPO = Path("/srv/alva/repos/alva-research-private")
EXP5 = REPO / "exp5-selective-semantic-leverage"
CAND = EXP5 / "candidates"
ADMISSION = EXP5 / "E5-FORMAL-ADMISSION-FREEZE-01.json"
SESSION_MANIFEST = EXP5 / "E5-FORMAL-SESSION-MANIFEST-1104-SUPERSEDING-01.json"
OUT = REPO / "reports/e5/mechanism-c"
EVIDENCE_TOKEN = "/".join(["", "srv", "alva", "evidence"])
BANNED = (EVIDENCE_TOKEN, "RESULT" + "-INDEX", "verifier" + ".json",
          "transcript" + ".json", "usage" + "-", "tool" + "-adoption",
          "disposition" + ".json")


def check_outcome_blind():
    src = Path(__file__).read_text(encoding="utf-8")
    for tok in BANNED:
        if tok in src:
            raise SystemExit(f"outcome-blind violation: banned token {tok} in extractor source")


def load_json(p):
    return json.loads(Path(p).read_text(encoding="utf-8"))


def form_span(text, open_idx):
    depth = 0
    i = open_idx
    while i < len(text):
        c = text[i]
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return i + 1
        i += 1
    return len(text)


def parse_forms(text):
    res = []
    for m in re.finditer(r"\((?:(fn|type))\s+([A-Za-z_][A-Za-z0-9_]*)", text):
        end = form_span(text, m.start())
        res.append(
            {"kind": m.group(1), "name": m.group(2), "raw": text[m.start() : end]}
        )
    return res


def params_of(fn_raw):
    m = re.search(r"\(params\b", fn_raw)
    if not m:
        return []
    end = form_span(fn_raw, m.start())
    body = fn_raw[m.start() : end]
    out = []
    for pm in re.finditer(r"\(param\s+([A-Za-z_][A-Za-z0-9_]*)", body):
        e2 = form_span(body, pm.start())
        seg = body[pm.start() : e2]
        out.append({"name": pm.group(1), "raw": seg})
    return out


def operative_map():
    out = {}
    man = load_json(SESSION_MANIFEST)
    for r in man.get("sessions") or []:
        c = r["candidate_id"]
        if c in out:
            continue
        ti = r.get("task_identity") or {}
        vi = r.get("verifier_identity") or {}
        tr = ti.get("canonical_text_reference_path", "")
        aff = tr.replace("/text", "/affordance", 1)
        out[c] = {
            "family": r.get("task_family"),
            "applicability": r.get("applicability"),
            "stratum_id": r.get("stratum_id"),
            "statement_path": REPO / Path(ti["statement_path"]),
            "text_ref": REPO / Path(tr),
            "aff_ref": REPO / Path(aff),
            "fixture": CAND / c / "fixture",
        }
    return out


def statement(cid, omap):
    p = omap[cid]["statement_path"]
    if not p.is_file():
        p = CAND / cid / "TASK-STATEMENT.json"
    return load_json(p)


def classify_obligations(obls):
    n = len(obls)
    lb = sum(1 for o in obls if o.get("load_bearing_designation", True))
    pres = sum(
        1
        for o in obls
        if re.search(r"do not change|unchanged|preserv|other (transition|function|behavior)",
                     o.get("statement_span", ""), re.I)
    )
    st = sum(
        1
        for o in obls
        if re.search(r"after it completes|is `true`|returns|transition|when .* (called|runs)|advances|moves",
                     o.get("statement_span", ""), re.I)
    )
    se = sum(
        1
        for o in obls
        if re.search(
            r"state-entry behavior so that|starts in .* instead of|new .* starts|constructor (change|entry)",
            o.get("statement_span", ""),
            re.I,
        )
    )
    return {
        "obligations_total": n,
        "obligations_load_bearing": lb,
        "obligations_preservation": pres,
        "obligations_state_transition": st,
        "obligations_state_entry": se,
        "obligations_other": max(0, lb - pres - st - se),
    }


def changed_line_span(a_lines, b_lines):
    """Approximate first/last differing line on the reference side."""
    sm = difflib.SequenceMatcher(a=a_lines, b=b_lines, autojunk=False)
    b_used = set()
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != "equal":
            b_used.update(range(j1, j2))
    if not b_used:
        return 0
    return max(b_used) - min(b_used) + 1


def module_features(cid: str, omap) -> dict:
    fx_dir = omap[cid]["fixture"] / "src"
    rf_dir = omap[cid]["text_ref"] / "src"
    files = sorted(p for p in fx_dir.glob("*.alva") if p.stem != "app")
    changed_defs = 0
    old_names, new_names = set(), set()
    refs = calls = 0
    direct, indirect = 0, 0
    depth = 0
    diff_lines = 0
    changed_source_lines = 0
    span = 0
    export_changed = False
    type_changed = False
    sig_changed = False
    param_changed = False
    eff_changed = False
    ctor_changed = False
    semantic_sites = 0
    affected_files = 0
    all_raw = {}
    for p in files:
        rf = rf_dir / p.name
        if not rf.is_file():
            continue
        fx = p.read_text(encoding="utf-8")
        rr = rf.read_text(encoding="utf-8")
        fa = parse_forms(fx)
        ra = parse_forms(rr)
        for line in difflib.unified_diff(fx.splitlines(), rr.splitlines(), lineterm=""):
            if line[:1] in "+-" and not line.startswith(("+++", "---")):
                diff_lines += 1
        changed_source_lines += sum(
            1
            for line in difflib.unified_diff(fx.splitlines(), rr.splitlines(), lineterm="")
            if line[:1] == "+" and not line.startswith("+++")
        )
        span = max(span, changed_line_span(fx.splitlines(), rr.splitlines()))
        fx_export = [ln for ln in fx.splitlines() if "(export" in ln]
        rr_export = [ln for ln in rr.splitlines() if "(export" in ln]
        if fx_export != rr_export:
            export_changed = True
        file_diff = False
        for i, f in enumerate(fa):
            if i >= len(ra):
                continue
            r = ra[i]
            if f["raw"] == r["raw"]:
                continue
            file_diff = True
            changed_defs += 1
            if f["name"] != r["name"]:
                old_names.add(f["name"])
                new_names.add(r["name"])
            else:
                old_names.add(f["name"])
                new_names.add(r["name"])
            fp = params_of(f["raw"])
            rp = params_of(r["raw"])
            if [x["raw"] for x in fp] != [x["raw"] for x in rp]:
                param_changed = True
                sig_changed = True
            fr = re.search(r"\(returns\b", f["raw"])
            rr2 = re.search(r"\(returns\b", r["raw"])
            if (fr is None) != (rr2 is None):
                sig_changed = True
            if "(eff io)" in f["raw"] and "(eff io)" not in r["raw"] or \
               "(eff io)" not in f["raw"] and "(eff io)" in r["raw"]:
                eff_changed = True
            if f["kind"] == "type":
                type_changed = True
            if f["kind"] == "fn" and re.match(r"(new_|make_|create_)", f["name"]):
                ctor_changed = True
        if file_diff:
            affected_files += 1
        # identifier reference counts in fixture text
        for n in old_names:
            refs += len(re.findall(r"\b" + re.escape(n) + r"\b", fx))
            calls += len(re.findall(r"\(call\s+" + re.escape(n) + r"\b", fx))
        all_raw[p.stem] = fx
    # caller closure in fixture modules
    all_forms = []
    for txt in all_raw.values():
        all_forms += parse_forms(txt)
    fnmap = {f["name"]: f["raw"] for f in all_forms if f["kind"] == "fn"}
    targets = set(old_names) & set(fnmap)
    level = set()
    seen = set()
    for f in all_forms:
        if f["kind"] != "fn":
            continue
        if any(
            re.search(r"\(call\s+" + re.escape(t) + r"\b", f["raw"]) for t in targets
        ):
            level.add(f["name"])
    direct = len(level)
    seen |= level
    cur = set(level)
    depth = 1 if cur else 0
    while cur:
        nxt = set()
        for f in all_forms:
            if f["kind"] != "fn" or f["name"] in seen:
                continue
            if any(
                re.search(r"\(call\s+" + re.escape(c) + r"\b", f["raw"]) for c in cur
            ):
                nxt.add(f["name"])
        if not nxt:
            break
        depth += 1
        seen |= nxt
        cur = nxt
    indirect = max(0, len(seen) - direct)
    semantic_sites = changed_defs + calls
    coupling_flags = {
        "symbol_binding_changed": int(old_names != new_names and len(old_names) > 0),
        "signature_changed": int(sig_changed),
        "parameter_list_changed": int(param_changed),
        "type_relation_changed": int(type_changed),
        "effect_changed": int(eff_changed),
        "constructor_state_entry_changed": int(ctor_changed),
        "caller_behavior_changed": int(calls > 0),
        "api_contract_changed": int(export_changed),
    }
    coupling_flags["multiple_categories"] = int(sum(coupling_flags.values()) >= 2)
    return {
        "changed_defs": changed_defs,
        "changed_old_names": ";".join(sorted(old_names)),
        "changed_new_names": ";".join(sorted(new_names)),
        "refs_changed_entity": refs,
        "call_sites_changed_entity": calls,
        "affected_files": affected_files,
        "affected_modules": min(1, affected_files),
        "direct_caller_fns": direct,
        "indirect_caller_fns": indirect,
        "max_propagation_depth": depth,
        "reference_diff_lines": diff_lines,
        "changed_source_lines": changed_source_lines,
        "semantic_sites_changed": semantic_sites,
        "changed_line_span": span,
        "files_changed_by_ref": affected_files,
        "total_diff_lines": diff_lines,
        "one_intent_multiple_edits": int(semantic_sites > 1),
        **coupling_flags,
    }


def main() -> int:
    check_outcome_blind()
    OUT.mkdir(parents=True, exist_ok=True)
    omap = operative_map()
    rows = []
    formal = load_json(ADMISSION)["formal_ids"]
    for cid in formal:
        om = omap[cid]
        stmt = statement(cid, omap)
        obls = stmt.get("obligation_set", [])
        obl = classify_obligations(obls)
        mf = module_features(cid, omap)
        aff_rec_p = om["aff_ref"] / "AFFORDANCE-APPLICATION-RECORD.json"
        aff_rec = load_json(aff_rec_p) if aff_rec_p.is_file() else {}
        tc = aff_rec.get("tool_call") or {}
        served = [
            x.strip()
            for x in re.split(r"[,\s]+", str(tc.get("obligation_id", "")))
            if x.strip()
        ]
        if om["family"] == "neutral":
            served = []
        total = obl["obligations_load_bearing"]
        coverage = (
            round(len(served) / total, 3)
            if total and om["family"] != "neutral"
            else None
        )
        row = {
            "candidate_id": cid,
            "family": om["family"],
            "applicability": om["applicability"],
            "stratum_id": stmt.get("stratum_id", om["stratum_id"]),
            **obl,
            "aff_family": (
                "neutral"
                if om["family"] == "neutral"
                else (tc.get("tool", "none") if tc else "none")
            ),
            "aff_served_obligations": ";".join(served),
            "affordance_coverage_fraction": coverage,
            "affordance_complete": int(
                bool(served) and set(served) == {
                    o.get("obligation_id")
                    for o in obls
                    if o.get("load_bearing_designation", True)
                }
            ),
            "obligations_requiring_extra_text": (
                max(0, total - len(served)) if served else total
            ),
            **mf,
        }
        rows.append(row)
    with open(OUT / "E5-STATIC-TASK-FEATURES.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print("rows", len(rows))
    print("columns", len(rows[0]))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
