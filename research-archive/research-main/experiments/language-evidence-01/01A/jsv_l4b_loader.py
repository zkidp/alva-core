#!/usr/bin/env python3
"""JSV-L4a deterministic loader (serialization only; adds per-case base URI)."""
import json, os

SUITE = "/home/ubuntu/replay/language-evidence-01a/json-schema-test-suite"
MANIFEST = "/home/ubuntu/replay/language-evidence-01a/JSV-L4B-MANIFEST.json"
OUT_DIR = "/home/ubuntu/replay/language-evidence-01a/cases_l4b"
REGISTRY = os.path.join(OUT_DIR, "registry.jsonl")

manifest = json.load(open(MANIFEST))
os.makedirs(OUT_DIR, exist_ok=True)

def lossless(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=False)

total = 0
structural_errors = []
with open(REGISTRY, "w", encoding="utf-8") as reg:
    for f in manifest["files"]:
        fpath = os.path.join(SUITE, "tests", "draft2020-12", f["file"])
        doc = json.load(open(fpath))
        if not isinstance(doc, list):
            structural_errors.append((f["file"], "top-level not a list"))
            continue
        base = "http://localhost:1234/" + f["file"]
        for gi, group in enumerate(f["groups"]):
            if not group["included"]:
                continue
            raw_group = json.load(open(fpath))[gi]
            schema = raw_group.get("schema")
            for ti, t in enumerate(raw_group.get("tests", [])):
                case_id = "%s__g%02d__t%02d" % (f["file"].replace(".json", ""), gi, ti)
                case = {"base": base, "schema": schema, "data": t.get("data"),
                        "expected_valid": t.get("valid")}
                with open(os.path.join(OUT_DIR, case_id + ".json"), "w",
                          encoding="utf-8") as ch:
                    ch.write(lossless(case))
                reg.write(json.dumps({
                    "case_id": case_id, "file": f["file"], "group": gi,
                    "group_description": raw_group.get("description"),
                    "test": ti, "test_description": t.get("description"),
                    "expected_valid": t.get("valid"), "base": base,
                }, ensure_ascii=False) + "\n")
                total += 1

print("cases emitted:", total)
print("structural errors:", len(structural_errors))
for e in structural_errors[:5]:
    print("  ", e)
if total != manifest["counts"]["included_tests"]:
    print("WARN: manifest denominator mismatch", total,
          manifest["counts"]["included_tests"])
