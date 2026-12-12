#!/usr/bin/env python3
"""Build the frozen JSV-L1 manifest from the pinned JSON-Schema-Test-Suite
draft2020-12 directory. Deterministic; written before the validator."""
import json, os, glob

SUITE = "/home/ubuntu/replay/language-evidence-01a/json-schema-test-suite"
DRAFT = "draft2020-12"
OUT = "/home/ubuntu/replay/language-evidence-01a/JSV-L1-MANIFEST.json"

L1 = {
    "type", "enum", "const",
    "minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum", "multipleOf",
    "minLength", "maxLength",
    "minItems", "maxItems",
    "required",
}
TOLERATED_META = {"$schema"}  # dialect metadata, semantically inert for a
                              # single-document L1 run (no refs, no $id scope)
FAMILY = {
    "type": "type",
    "enum": "enum/const", "const": "enum/const",
    "minimum": "numeric", "maximum": "numeric",
    "exclusiveMinimum": "numeric", "exclusiveMaximum": "numeric",
    "multipleOf": "numeric",
    "minLength": "string-length", "maxLength": "string-length",
    "minItems": "array-size", "maxItems": "array-size",
    "required": "required",
}

def walk_keys(node):
    keys = []
    if isinstance(node, dict):
        for k, v in node.items():
            keys.append(k)
            keys.extend(walk_keys(v))
    elif isinstance(node, list):
        for v in node:
            keys.extend(walk_keys(v))
    return keys

manifest = {
    "suite_commit": "6648e8194c69697b2e1a15fe76a06a480b183a51",
    "draft": DRAFT,
    "l1_keywords": sorted(L1),
    "files": [],
}
counts = {"included_tests": 0, "excluded_tests": 0,
          "included_groups": 0, "excluded_groups": 0}

for path in sorted(glob.glob(os.path.join(SUITE, "tests", DRAFT, "*.json"))):
    fname = os.path.basename(path)
    doc = json.load(open(path))
    fentry = {"file": fname, "groups": []}
    for g in doc:
        schema = g.get("schema")
        keys = set(walk_keys(schema))
        non_l1 = sorted(keys - L1 - TOLERATED_META)
        included = not non_l1
        family = sorted({FAMILY[k] for k in keys if k in FAMILY})
        reason = ("keywords outside JSV-L1: " + ",".join(non_l1)) if non_l1 else ""
        tests = [{"description": t.get("description"), "valid": t.get("valid")}
                 for t in g.get("tests", [])]
        fentry["groups"].append({
            "description": g.get("description"),
            "family": family,
            "included": included,
            "exclusion_reason": reason,
            "test_count": len(tests),
            "tests": tests,
        })
        if included:
            counts["included_groups"] += 1
            counts["included_tests"] += len(tests)
        else:
            counts["excluded_groups"] += 1
            counts["excluded_tests"] += len(tests)
    manifest["files"].append(fentry)

manifest["counts"] = counts
json.dump(manifest, open(OUT, "w"), indent=1)
print("files:", len(manifest["files"]))
print("counts:", counts)
print("denominator (included tests):", counts["included_tests"])
print("saved:", OUT)
