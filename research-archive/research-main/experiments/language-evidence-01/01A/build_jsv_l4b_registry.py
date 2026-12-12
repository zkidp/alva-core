#!/usr/bin/env python3
"""JSV-L4b resource registry (same boundary/content as L4a; separate file for
level isolation)."""
import json, os, glob

SUITE = "/home/ubuntu/replay/language-evidence-01a/json-schema-test-suite"
OUT = "/home/ubuntu/replay/language-evidence-01a/JSV-L4B-REGISTRY.json"


def resolve(ref, base):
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
for uri, doc in list(registry.items()):
    if isinstance(doc, dict) and isinstance(doc.get("$id"), str):
        registry[resolve(doc["$id"], uri)] = doc

json.dump(registry, open(OUT, "w"), ensure_ascii=False, indent=1)
print("registry entries:", len(registry))
print("saved:", OUT)
