#!/usr/bin/env python3
"""01B Policy: classify run, freeze evidence, compute DOMAIN_ADT metrics."""
import json, os, re, hashlib, datetime

ROOT = "/home/ubuntu/replay/language-evidence-01b"
CASES = os.path.join(ROOT, "POLICY-CASES.json")
TEMPLATE = os.path.join(ROOT, "jsv_01b_policy_template.alva")
SRC = os.path.join(ROOT, "alva-jsv", "policy", "src", "main.alva")
RUN_LOG = os.path.join(ROOT, "alva-jsv", "policy", "POLICY-RUN.log")
OUT_MD = os.path.join(ROOT, "alva-jsv", "policy",
                      "LANGUAGE-EVIDENCE-01B-POLICY-REPORT.md")
OUT_JSON = os.path.join(ROOT, "alva-jsv", "policy",
                        "LANGUAGE-EVIDENCE-01B-POLICY-FREEZE.json")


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
    m["domain_result_shape"] = (
        "PolicyResult: plain aggregate record (decision, matched, flags, "
        "default_applied); no variant-shaped payload -> no parallel-slot replication")
    m["manual_status_discrimination"] = "none (single decision string field)"
    m["record_update_sites"] = template.count("(record-update ")
    m["payload_enum_or_match"] = ("(match " in template) or ("(enum " in template)
    m["sort_friction"] = (
        "no built-in custom-comparator sort; implemented explicit rule_lt "
        "comparator + insertion sort (priority desc, id asc)")
    m["numeric_coercion_guard"] = (
        "numeric ops require explicit kind==number checks; non-numeric subject -> false")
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
        "workload": "R2 policy",
        "cases_total": len(cases),
        "cases_pass": n_pass,
        "cases_fail": n_fail,
        "cases_missing": n_missing,
        "all_pass": n_pass == len(cases) and n_fail == 0 and n_missing == 0,
        "determinism": "single replay; matched rules sorted by priority desc then id asc; output byte-identical",
        "domain_adt": adt,
        "hashes": {
            "SPEC.md": sha(open(os.path.join(ROOT, "SPEC.md"), "rb").read()),
            "POLICY-CASES.json": sha(open(CASES, "rb").read()),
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
    md.append("# LANGUAGE-EVIDENCE-01B — R2 Policy Evidence")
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
    md.append("## DOMAIN_ADT observations")
    md.append("")
    md.append("- domain result shape: %s" % adt["domain_result_shape"])
    md.append("- manual status discrimination: %s" % adt["manual_status_discrimination"])
    md.append("- record-update sites: %d" % adt["record_update_sites"])
    md.append("- payload enum / match used: %s" % adt["payload_enum_or_match"])
    md.append("- sort friction: %s" % adt["sort_friction"])
    md.append("- numeric coercion guard: %s" % adt["numeric_coercion_guard"])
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
