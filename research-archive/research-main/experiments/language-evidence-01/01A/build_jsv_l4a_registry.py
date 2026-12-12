#!/usr/bin/env python3
"""Build the JSV-L4a schema-agnostic resource registry.

Boundary (protocol Appendix A): registry maps URI -> raw generic Json
document. It does NOT resolve $ref/$id/anchor; it only indexes:
  1. every file under remotes/ at "http://localhost:1234/" + relpath
  2. each document's top-level declared $id (absolute URI) -> same document
Nested $id registration happens on the Alva side during validation.
"""
import json, os, glob

SUITE = "/home/ubuntu/replay/language-evidence-01a/json-schema-test-suite"
OUT = "/home/ubuntu/replay/language-evidence-01a/JSV-L4A-REGISTRY.json"


def resolve(ref, base):
    """Minimal RFC3986-ish resolution (classification/indexing only)."""
    if "#" in ref:
        uri_part, frag = ref.split("#", 1)
    else:
        uri_part, frag = ref, None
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


registry = {}
for path in sorted(glob.glob(os.path.join(SUITE, "remotes", "**", "*.json"), recursive=True)):
    rel = os.path.relpath(path, os.path.join(SUITE, "remotes")).replace(os.sep, "/")
    doc = json.load(open(path))
    registry["http://localhost:1234/" + rel] = doc

# top-level declared $id -> same doc (mechanical read of a single key)
for path in list(registry.values()):
    if isinstance(path, str):
        pass
for uri, doc in list(registry.items()):
    if isinstance(doc, dict) and isinstance(doc.get("$id"), str):
        abs_id = resolve(doc["$id"], uri)
        registry[abs_id] = doc

json.dump(registry, open(OUT, "w"), ensure_ascii=False, indent=1)
print("registry entries:", len(registry))
print("saved:", OUT)
