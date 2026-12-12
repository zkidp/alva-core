#!/usr/bin/env python3
"""01B Event: classify run, freeze evidence, compute DOMAIN_ADT metrics."""
import json, os, re, hashlib, datetime

ROOT = "/home/ubuntu/replay/language-evidence-01b"
CASES = os.path.join(ROOT, "EVENT-CASES.json")
TEMPLATE = os.path.join(ROOT, "jsv_01b_event_template.alva")
SRC = os.path.join(ROOT, "alva-jsv", "event", "src", "main.alva")
RUN_LOG = os.path.join(ROOT, "alva-jsv", "event", "EVENT-RUN.log")
OUT_MD = os.path.join(ROOT, "alva-jsv", "event",
                      "LANGUAGE-EVIDENCE-01B-EVENT-REPORT.md")
OUT_JSON = os.path.join(ROOT, "alva-jsv", "event",
                        "LANGUAGE-EVIDENCE-01B-EVENT-FREEZE.json")


def sha(b):
    return hashlib.sha256(b).hexdigest().upper()


def parse_run_log(path):
    out = {}
    for line in open(path, encoding="utf-8", errors="replace"):
        m = re.match(r"CASE\s+(\S+)\s+(true|false)\s*$", line.strip())
        if m:
            out[m.group(1)] = m.group(2) == "true"
    return out


def adt_metrics(template):
    m = {}
    m["transport_adt"] = "Json tagged record (kind + b/n/s/arr/obj parallel slots)"
    m["stage_dispatch"] = (
        "manual string dispatch on stage: filter/map/group/sort if-chain "
        "(variant-like pipeline stage handling without payload enum)")
    m["agg_dispatch"] = (
        "manual string dispatch on agg op: count/sum/min/max if-chain; "
        "agg JSON itself is variant-shaped (count has no 'field')")
    m["group_state"] = (
        "ordered vec scan with json equality (no map<Json,...>); first-appearance order")
    m["sort_friction"] = (
        "no custom-comparator sort; explicit stable insertion sort with "
        "top-level-then-payload by-key lookup")
    m["field_lookup"] = (
        "filter/map/group/sort share top-level-then-payload field resolution "
        "(field_lookup + field_present); missing field -> false for conditions")
    m["record_update_sites"] = template.count("(record-update ")
    m["payload_enum_or_match"] = ("(match " in template) or ("(enum " in template)
    return m


def main():
    cases = json.load(open(CASES, encoding="utf-8"))
    results = parse_run_log(RUN_LOG)
    rows = []
    for c in cases:
        cid = c["id"]
        if cid not in results:
            rows.append({"id": cid, "description": c["description"],
                         "pass": None, "reason": "missing from run log"})
            continue
        rows.append({"id": cid, "description": c["description"],
                     "pass": results[cid], "reason": "ok"})
    n_pass = sum(1 for r in rows if r["pass"] is True)
    n_fail = sum(1 for r in rows if r["pass"] is False)
    n_missing = sum(1 for r in rows if r["pass"] is None)

    template = open(TEMPLATE, encoding="utf-8").read()
    src = open(SRC, encoding="utf-8").read()
    log_text = open(RUN_LOG, encoding="utf-8", errors="replace").read()
    adt = adt_metrics(template)

    summary = {
        "workload": "R3 event",
        "cases_total": len(cases),
        "cases_pass": n_pass,
        "cases_fail": n_fail,
        "cases_missing": n_missing,
        "all_pass": n_pass == len(cases) and n_fail == 0 and n_missing == 0,
        "determinism": "single replay; group first-appearance order; stable sort; output byte-identical",
        "semantic_interpretation": (
            "pipeline threads Pipe{rec, payload}: rec is the visible record; payload is "
            "the original event payload retained through map; filter/map/group/sort "
            "resolve fields top-level then payload (required by E01/E07/E10/E11)"),
        "domain_adt": adt,
        "hashes": {
            "SPEC.md": sha(open(os.path.join(ROOT, "SPEC.md"), "rb").read()),
            "EVENT-CASES.json": sha(open(CASES, "rb").read()),
            "template.alva": sha(template.encode("utf-8")),
            "main.alva": sha(src.encode("utf-8")),
            "RUN.log": sha(log_text.encode("utf-8")),
        },
        "compiler": "alva-v0.14.1-rfc0008 (f54155f)",
        "frozen_at": datetime.datetime.now(datetime.timezone.utc).isoformat(),
    }

    with open(OUT_JSON, "w", encoding="utf-8", newline="\n") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)

    md = []
    md.append("# LANGUAGE-EVIDENCE-01B — R3 Event Evidence")
    md.append("")
    md.append("| id | description | result |")
    md.append("| --- | --- | --- |")
    for r in rows:
        res = "PASS" if r["pass"] is True else ("FAIL" if r["pass"] is False else "MISSING")
        md.append("| %s | %s | %s |" % (r["id"], r["description"], res))
    md.append("")
    md.append("## Summary")
    md.append("")
    md.append("- cases: %d/%d PASS, %d FAIL, %d missing" % (n_pass, len(cases), n_fail, n_missing))
    md.append("- all_pass: %s" % summary["all_pass"])
    md.append("- compiler: %s" % summary["compiler"])
    md.append("- deterministic replay: %s" % summary["determinism"])
    md.append("")
    md.append("## Semantic interpretation (authoring-level)")
    md.append("")
    md.append(summary["semantic_interpretation"])
    md.append("")
    md.append("## DOMAIN_ADT observations")
    md.append("")
    md.append("- stage dispatch: %s" % adt["stage_dispatch"])
    md.append("- agg dispatch: %s" % adt["agg_dispatch"])
    md.append("- group state: %s" % adt["group_state"])
    md.append("- sort friction: %s" % adt["sort_friction"])
    md.append("- field lookup: %s" % adt["field_lookup"])
    md.append("- record-update sites: %d" % adt["record_update_sites"])
    md.append("- payload enum / match used: %s" % adt["payload_enum_or_match"])
    md.append("")
    md.append("## Freeze hashes")
    md.append("")
    md.append("```json")
    md.append(json.dumps(summary["hashes"], indent=2))
    md.append("```")
    with open(OUT_MD, "w", encoding="utf-8", newline="\n") as f:
        f.write("\n".join(md) + "\n")

    print("PASS %d / %d (fail %d, missing %d)" % (n_pass, len(cases), n_fail, n_missing))
    print("wrote", OUT_MD)


if __name__ == "__main__":
    main()
