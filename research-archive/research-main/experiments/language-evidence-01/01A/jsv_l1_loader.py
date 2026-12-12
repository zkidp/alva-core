#!/usr/bin/env python3
"""JSV-L1 deterministic loader.

Boundary: JSON serialization only. Parses official test files to extract
{schema, data, valid}; re-serializes schema/data losslessly; transports to
Alva as JSON text. It MUST NOT interpret schema semantics (no typed
constraints, no $ref resolution, no type judgment, no required/enum eval).
"""
import json, os, sys

SUITE = "/home/ubuntu/replay/language-evidence-01a/json-schema-test-suite"
MANIFEST = "/home/ubuntu/replay/language-evidence-01a/JSV-L1-MANIFEST.json"
OUT_DIR = "/home/ubuntu/replay/language-evidence-01a/cases"
REGISTRY = os.path.join(OUT_DIR, "registry.jsonl")

manifest = json.load(open(MANIFEST))
os.makedirs(OUT_DIR, exist_ok=True)

def lossless(obj):
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"),
                      sort_keys=False)

total = 0
structural_errors = []
with open(REGISTRY, "w", encoding="utf-8") as reg:
    for f in manifest["files"]:
        fpath = os.path.join(SUITE, "tests", "draft2020-12", f["file"])
        doc = json.load(open(fpath))
        if not isinstance(doc, list):
            structural_errors.append((f["file"], "top-level not a list"))
            continue
        for gi, group in enumerate(f["groups"]):
            if not group["included"]:
                continue
            gpath = os.path.join(SUITE, "tests", "draft2020-12", f["file"])
            raw_group = json.load(open(gpath))[gi]
            for key in ("description", "schema", "tests"):
                if key not in raw_group:
                    structural_errors.append((f["file"], gi, "missing " + key))
            schema = raw_group.get("schema")
            for ti, t in enumerate(raw_group.get("tests", [])):
                if not isinstance(t, dict) or "data" not in t or "valid" not in t:
                    structural_errors.append((f["file"], gi, ti, "bad test"))
                    continue
                case_id = "%s__g%02d__t%02d" % (f["file"].replace(".json", ""), gi, ti)
                case = {"schema": schema, "data": t.get("data"),
                        "expected_valid": t.get("valid")}
                with open(os.path.join(OUT_DIR, case_id + ".json"), "w",
                          encoding="utf-8") as ch:
                    ch.write(lossless(case))
                reg.write(json.dumps({
                    "case_id": case_id, "file": f["file"], "group": gi,
                    "group_description": raw_group.get("description"),
                    "test": ti, "test_description": t.get("description"),
                    "expected_valid": t.get("valid"),
                }, ensure_ascii=False) + "\n")
                total += 1

print("cases emitted:", total)
print("structural errors:", len(structural_errors))
for e in structural_errors[:5]:
    print("  ", e)
if total != manifest["counts"]["included_tests"]:
    print("WARN: manifest denominator mismatch", total,
          manifest["counts"]["included_tests"])
