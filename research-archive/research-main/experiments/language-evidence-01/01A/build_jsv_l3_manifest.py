#!/usr/bin/env python3
"""Build the frozen JSV-L3 manifest from the pinned JSON-Schema-Test-Suite
draft2020-12 directory. Deterministic; written before the L3 validator.

Inclusion rule (pre-registered, same discipline as L2):
  group included iff schema-position keywords are a subset of
  L1 U L2 U {allOf, anyOf, oneOf, not, if, then, else} U {$schema}.
  Bare-boolean top-level schemas are excluded (JSV-L1 core); boolean
  SUBSCHEMAS inside composition applicators are legal operands and are
  included (they contribute no schema-position keys).
Property names are not keywords.
"""
import json, os, glob

SUITE = "/home/ubuntu/replay/language-evidence-01a/json-schema-test-suite"
DRAFT = "draft2020-12"
OUT = "/home/ubuntu/replay/language-evidence-01a/JSV-L3-MANIFEST.json"

L1 = {
    "type", "enum", "const",
    "minimum", "maximum", "exclusiveMinimum", "exclusiveMaximum", "multipleOf",
    "minLength", "maxLength",
    "minItems", "maxItems",
    "required",
}
L2 = {
    "properties", "additionalProperties", "items", "prefixItems",
    "contains", "minProperties", "maxProperties", "uniqueItems",
}
L3 = {"allOf", "anyOf", "oneOf", "not", "if", "then", "else"}
ALLOW = L1 | L2 | L3
TOLERATED_META = {"$schema"}

MAP_SCHEMAS = {"properties", "patternProperties", "$defs", "dependentSchemas"}
SUB_SCHEMAS = {
    "additionalProperties", "items", "contains", "not", "if", "then", "else",
    "propertyNames", "unevaluatedProperties", "unevaluatedItems",
    "additionalItems",
}
ARR_SCHEMAS = {"prefixItems", "allOf", "anyOf", "oneOf"}

FAMILY = {
    "type": "type",
    "enum": "enum/const", "const": "enum/const",
    "minimum": "numeric", "maximum": "numeric",
    "exclusiveMinimum": "numeric", "exclusiveMaximum": "numeric",
    "multipleOf": "numeric",
    "minLength": "string-length", "maxLength": "string-length",
    "minItems": "array-size", "maxItems": "array-size",
    "required": "required",
    "properties": "objects", "additionalProperties": "objects",
    "minProperties": "objects", "maxProperties": "objects",
    "items": "arrays", "prefixItems": "arrays",
    "contains": "arrays", "uniqueItems": "arrays",
    "allOf": "composition", "anyOf": "composition", "oneOf": "composition",
    "not": "composition", "if": "composition",
    "then": "composition", "else": "composition",
}


def schema_position_keys(node):
    if not isinstance(node, dict):
        return set()
    ks = set(node.keys())
    for k, v in node.items():
        if k in MAP_SCHEMAS and isinstance(v, dict):
            for sub in v.values():
                ks |= schema_position_keys(sub)
        elif k in SUB_SCHEMAS:
            ks |= schema_position_keys(v)
        elif k in ARR_SCHEMAS and isinstance(v, list):
            for sub in v:
                ks |= schema_position_keys(sub)
    return ks


manifest = {
    "suite_commit": "6648e8194c69697b2e1a15fe76a06a480b183a51",
    "draft": DRAFT,
    "level": "JSV-L3",
    "inclusion_rule": (
        "schema-position keywords subset of L1 U L2 U composition U {$schema}; "
        "bare-boolean top-level schemas excluded (JSV-L1 core); boolean "
        "subschemas inside composition applicators included; property names "
        "are not keywords"
    ),
    "l1_keywords_allowed": sorted(L1),
    "l2_keywords_allowed": sorted(L2),
    "l3_keywords": sorted(L3),
    "files": [],
}
counts = {
    "included_tests": 0, "excluded_tests": 0,
    "included_groups": 0, "excluded_groups": 0,
}

for path in sorted(glob.glob(os.path.join(SUITE, "tests", DRAFT, "*.json"))):
    fname = os.path.basename(path)
    doc = json.load(open(path))
    fentry = {"file": fname, "groups": []}
    for g in doc:
        schema = g.get("schema")
        tests = [{"description": t.get("description"), "valid": t.get("valid")}
                 for t in g.get("tests", [])]
        if isinstance(schema, bool):
            fentry["groups"].append({
                "description": g.get("description"),
                "family": [],
                "included": False,
                "exclusion_reason": "boolean schema (JSV-L1 core)",
                "test_count": len(tests),
                "tests": tests,
            })
            counts["excluded_groups"] += 1
            counts["excluded_tests"] += len(tests)
            continue
        keys = schema_position_keys(schema)
        non = sorted(keys - ALLOW - TOLERATED_META)
        included = not non
        family = sorted({FAMILY[k] for k in keys if k in FAMILY})
        reason = ("keywords outside JSV-L3: " + ",".join(non)) if non else ""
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
