#!/usr/bin/env python3
"""Verify the C1 freeze manifest against the live candidate trees.

Reads C1-FREEZE-MANIFEST.md, recomputes the same hashes (candidate.json,
fixture tree, qualification record, verifier, harness), and exits 0 only if
all match.
"""

import hashlib
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                     # e3-feasibility
ALVA_TESTS = r"%USERPROFILE%\Desktop\alva-repos\alva-core\tests\e3"


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, "rb") as fh:
        for chunk in iter(lambda: fh.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def fixture_tree_sha256(fixture_dir):
    h = hashlib.sha256()
    for root, _, files in os.walk(fixture_dir):
        for fn in sorted(files):
            fp = os.path.join(root, fn)
            rel = os.path.relpath(fp, fixture_dir).replace("\\", "/")
            h.update(rel.encode())
            h.update(sha256_file(fp).encode())
    return h.hexdigest()


def main():
    manifest_path = os.path.join(ROOT, "C1-FREEZE-MANIFEST.md")
    text = open(manifest_path, encoding="utf-8").read()
    expected = {}
    for m in re.finditer(r"^\| (M\d\d|N\d\d) \| `(\w{64})` \| `(\w{64})` \|",
                         text, re.M):
        expected[m.group(1)] = (m.group(2), m.group(3))
    failures = []
    for cid, (eman, etree) in sorted(expected.items()):
        cand_dir = os.path.join(ALVA_TESTS, "candidates", cid)
        live_man = sha256_file(os.path.join(cand_dir, "candidate.json"))
        live_tree = fixture_tree_sha256(os.path.join(cand_dir, "fixture"))
        if live_man != eman or live_tree != etree:
            failures.append(f"{cid}: manifest {live_man[:12]}!={eman[:12]} "
                            f"or tree {live_tree[:12]}!={etree[:12]}")
    rec = os.path.join(ALVA_TESTS, "candidates", "QUALIFICATION-RECORD.jsonl")
    verifier = os.path.join(ALVA_TESTS, "qualify", "hidden_verifier.py")
    harness = os.path.join(ALVA_TESTS, "qualify", "qualify_candidate.py")
    for label, path in [("qualification record", rec),
                        ("hidden_verifier.py", verifier),
                        ("qualify_candidate.py", harness)]:
        m = re.search(rf"\| {label} \| `(\w{{64}})` \|", text)
        if not m or sha256_file(path) != m.group(1):
            failures.append(f"{label}: hash mismatch")
    if failures:
        print("FREEZE VERIFY: FAIL")
        for f in failures:
            print("  ", f)
        return 1
    print(f"FREEZE VERIFY: PASS ({len(expected)} candidates + 3 tool files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
