#!/usr/bin/env python3
"""Build the frozen JSV-L5a manifest (annotation/state core).

Files: unevaluatedProperties.json / unevaluatedItems.json /
dependentSchemas.json. Inclusion (Appendix D): root + transitive resources
within L1..L4b U {unevaluatedProperties, unevaluatedItems, dependentSchemas}
U {$schema} U annotations; patternProperties excluded (L5b); semantic
dependency rule applied.
"""
import json, os, glob

SUITE = "/home/ubuntu/replay/language-evidence-01a/json-schema-test-suite"
DRAFT = "draft2020-12"
REGISTRY = json.load(open("/home/ubuntu/replay/language-evidence-01a/JSV-L4B-REGISTRY.json"))
OUT = "/home/ubuntu/replay/language-evidence-01a/JSV-L5A-MANIFEST.json"

L1 = {"type", "enum", "const", "minimum", "maximum", "exclusiveMinimum",
      "exclusiveMaximum", "multipleOf", "minLength", "maxLength",
      "minItems", "maxItems", "required"}
L2 = {"properties", "additionalProperties", "items", "prefixItems", "contains",
      "minProperties", "maxProperties", "uniqueItems"}
L3 = {"allOf", "anyOf", "oneOf", "not", "if", "then", "else"}
L4 = {"$defs", "$ref", "$id", "$anchor", "$dynamicRef", "$dynamicAnchor"}
L5A = {"unevaluatedProperties", "unevaluatedItems", "dependentSchemas"}
ADMITTED = L1 | L2 | L3 | L4 | L5A
TOL = {"$schema", "description", "title", "$comment", "default", "examples",
       "deprecated", "readOnly", "writeOnly"}

MAP_SCHEMAS = {"properties", "patternProperties", "$defs", "dependentSchemas"}
SUB_SCHEMAS = {"additionalProperties", "items", "contains", "not", "if", "then",
               "else", "propertyNames", "unevaluatedProperties",
               "unevaluatedItems", "additionalItems"}
ARR_SCHEMAS = {"prefixItems", "allOf", "anyOf", "oneOf"}

FAMILY = {
    "unevaluatedProperties": "state", "unevaluatedItems": "state",
    "dependentSchemas": "state",
    "$dynamicRef": "dynamic-refs", "$dynamicAnchor": "dynamic-refs",
    "$defs": "refs", "$ref": "refs", "$id": "refs", "$anchor": "refs",
    "allOf": "composition", "anyOf": "composition", "oneOf": "composition",
    "not": "composition", "if": "composition", "then": "composition",
    "else": "composition",
    "type": "type", "enum": "enum/const", "const": "enum/const",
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
}


def resolve(ref, base):
    if "#" in ref:
        uri_part, frag = ref.split("#", 1)
    else:
        uri_part, frag = ref, None
    if uri_part.startswith("./"):
        uri_part = uri_part[2:]
    if uri_part == "":
        uri = base
    elif "://" in uri_part or uri_part.startswith("urn:") or uri_part.startswith("file:"):
        uri = uri_part
    elif uri_part.startswith("/"):
        se = base.find("://")
        ae = base.find("/", se + 3)
        uri = base[:ae] + uri_part
    else:
        uri = (base + uri_part) if base.endswith("/") else base[: base.rfind("/") + 1] + uri_part
    return uri


class Closure:
    def __init__(self, root, root_base):
        self.keys = set()
        self.refs = []
        self.id_map = {root_base: root}
        self.visited = set()
        self.walked_uris = set()
        self.problems = []
        self.walk_doc(root, root_base)
        self.expand()

    def walk_doc(self, doc, base):
        if id(doc) in self.visited:
            return
        self.visited.add(id(doc))

        def walk(node, b):
            if not isinstance(node, dict):
                return
            self.keys.update(node.keys())
            if isinstance(node.get("$id"), str):
                rid = resolve(node["$id"], b)
                b = rid
                self.id_map[rid] = node
            for rk in ("$ref", "$dynamicRef"):
                if isinstance(node.get(rk), str):
                    self.refs.append((node[rk], b))
            for k, v in node.items():
                if k in MAP_SCHEMAS and isinstance(v, dict):
                    for sub in v.values():
                        walk(sub, b)
                elif k in SUB_SCHEMAS:
                    walk(v, b)
                elif k in ARR_SCHEMAS and isinstance(v, list):
                    for sub in v:
                        walk(sub, b)

        walk(doc, base)

    def expand(self):
        idx = 0
        while idx < len(self.refs):
            ref, base = self.refs[idx]
            idx += 1
            uri, frag = resolve(ref, base), None
            if uri in self.id_map or uri in self.walked_uris:
                continue
            if uri in REGISTRY:
                self.walked_uris.add(uri)
                self.walk_doc(REGISTRY[uri], uri)
            else:
                self.problems.append("unresolvable ref target: " + uri)


CUSTOM_META = "https://json-schema.org/draft/2020-12/schema"


def custom_metaschema(schema):
    return (isinstance(schema, dict) and isinstance(schema.get("$schema"), str)
            and schema["$schema"] != CUSTOM_META)


manifest = {
    "suite_commit": "6648e8194c69697b2e1a15fe76a06a480b183a51",
    "draft": DRAFT,
    "level": "JSV-L5a",
    "inclusion_rule": (
        "root + transitive resources within L1..L4b U "
        "{unevaluatedProperties, unevaluatedItems, dependentSchemas} U "
        "{$schema} U annotations; patternProperties excluded (L5b); custom "
        "metaschema excluded (semantic dependency)"
    ),
    "l5a_keywords": sorted(L5A),
    "files": [],
}
counts = {"included_tests": 0, "excluded_tests": 0,
          "included_groups": 0, "excluded_groups": 0}

core_files = ["unevaluatedProperties.json", "unevaluatedItems.json",
              "dependentSchemas.json"]
for path in sorted(glob.glob(os.path.join(SUITE, "tests", DRAFT, "*.json"))):
    fname = os.path.basename(path)
    if fname not in core_files:
        continue
    doc = json.load(open(path))
    fentry = {"file": fname, "groups": []}
    for g in doc:
        schema = g.get("schema")
        tests = [{"description": t.get("description"), "valid": t.get("valid")}
                 for t in g.get("tests", [])]
        if isinstance(schema, bool):
            fentry["groups"].append({"description": g.get("description"),
                "family": [], "included": False,
                "exclusion_reason": "boolean schema (JSV-L1 core)",
                "test_count": len(tests), "tests": tests})
            counts["excluded_groups"] += 1
            counts["excluded_tests"] += len(tests)
            continue
        if custom_metaschema(schema):
            fentry["groups"].append({"description": g.get("description"),
                "family": [], "included": False,
                "exclusion_reason": "semantic dependency: custom $schema",
                "test_count": len(tests), "tests": tests})
            counts["excluded_groups"] += 1
            counts["excluded_tests"] += len(tests)
            continue
        cl = Closure(schema, "http://localhost:1234/" + fname)
        non = sorted(cl.keys - ADMITTED - TOL)
        included = not non and not cl.problems
        family = sorted({FAMILY[k] for k in cl.keys if k in FAMILY})
        reason = ""
        if non:
            reason = "keywords outside JSV-L5a: " + ",".join(non)
        elif cl.problems:
            reason = "closure: " + cl.problems[0]
        fentry["groups"].append({"description": g.get("description"),
            "family": family, "included": included,
            "exclusion_reason": reason, "test_count": len(tests), "tests": tests})
        if included:
            counts["included_groups"] += 1
            counts["included_tests"] += len(tests)
        else:
            counts["excluded_groups"] += 1
            counts["excluded_tests"] += len(tests)
    manifest["files"].append(fentry)

manifest["counts"] = counts
json.dump(manifest, open(OUT, "w"), indent=1)
print("counts:", counts)
print("denominator (included tests):", counts["included_tests"])
print("saved:", OUT)
