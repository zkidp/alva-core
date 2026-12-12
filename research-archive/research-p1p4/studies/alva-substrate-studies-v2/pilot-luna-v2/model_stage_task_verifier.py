#!/usr/bin/env python3
"""Reference-blind prospective final verifier for SS1 and SS2."""
from __future__ import annotations

import argparse
import json
import re
import subprocess
from pathlib import Path


def sources(project: Path) -> str:
    return "\n".join(p.read_text(encoding="utf-8") for p in sorted((project / "src").glob("*.alva")))


def function_block(text: str, name: str) -> str:
    short = name.split(".")[-1]
    marker = re.search(rf"\(fn\s+{re.escape(short)}\b", text)
    if not marker:
        return ""
    start = marker.start()
    depth = 0
    for pos in range(start, len(text)):
        if text[pos] == "(":
            depth += 1
        elif text[pos] == ")":
            depth -= 1
            if depth == 0:
                return text[start : pos + 1]
    return ""


def exact_arity(block: str, expected: int) -> bool:
    params = re.search(r"\(params\s*((?:\(param\s+[^()]*(?:\([^()]*(?:\([^()]*\)[^()]*)*\)[^()]*)*\)\s*)*)\)", block)
    return bool(params) and len(re.findall(r"\(param\s+", params.group(1))) == expected


def effect(block: str) -> str | None:
    if re.search(r"\(eff\s+io\)", block):
        return "io"
    if "(pure)" in block:
        return "pure"
    return None


def observed_increment(text: str, names: list[str]) -> int | None:
    total = 0
    for full in names:
        block = function_block(text, full)
        if not block:
            return None
        body = re.search(r"\(body\s+(.+)\)\s*\)$", block, re.S)
        if not body:
            return None
        expr = body.group(1)
        values = [int(v) for v in re.findall(r"\(int\s+(-?\d+)\)", expr)]
        total += sum(v for v in values if v != 0)
    return total


def root_preserved(text: str, predicate: dict) -> bool:
    op = predicate["operation"]
    pre = predicate["pre_entity"].split(".")[-1]
    post = predicate["post_entity"].split(".")[-1]
    post_exists = bool(re.search(rf"\(fn\s+{re.escape(post)}\b", text))
    if "rename" in op or "change_export" in op:
        return post_exists and not bool(re.search(rf"\(fn\s+{re.escape(pre)}\b", text))
    if "change_effect" in op:
        return effect(function_block(text, predicate["post_entity"])) == "io"
    if "change_signature" in op:
        return exact_arity(function_block(text, predicate["post_entity"]), 2)
    if "change_contract" in op or "change_invariant" in op:
        return post_exists
    return post_exists


def verify(project: Path, oracle: dict, binary: Path) -> dict:
    check = subprocess.run([str(binary), "project", "check", str(project / "alva.toml"), "--json"], text=True, capture_output=True)
    text = sources(project)
    p = oracle["predicates"]
    target_block = function_block(text, p["TARGET_ENTITY"]["value"])
    results = {
        "COMPILER": check.returncode == 0,
        "TARGET_ENTITY": bool(target_block),
        "ARITY": exact_arity(target_block, p["ARITY"]["value"]),
        "EFFECT": effect(target_block) == p["EFFECT"]["value"],
        "PRECONDITION": f"(pre (>= (ref x) (int {p['PRECONDITION']['value']})))" in target_block,
        "BEHAVIOR": observed_increment(text, p["BEHAVIOR"]["sources"]) == p["BEHAVIOR"]["value"],
        "DEPENDENT_CONSISTENCY": check.returncode == 0,
    }
    if "ROOT_CHANGE_PRESERVED" in p:
        results["ROOT_CHANGE_PRESERVED"] = root_preserved(text, p["ROOT_CHANGE_PRESERVED"])
    return {
        "schema_version": "alva-v2-model-stage-verifier-result-v1",
        "status": "PASS" if all(results.values()) else "FAIL",
        "predicates": results,
        "compiler_returncode": check.returncode,
        "compiler_stdout_tail": check.stdout[-4000:],
        "compiler_stderr_tail": check.stderr[-4000:],
        "reference_tree_accessed": False,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", type=Path, required=True)
    parser.add_argument("--oracle", type=Path, required=True)
    parser.add_argument("--binary", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = verify(args.project, json.loads(args.oracle.read_text(encoding="utf-8")), args.binary)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(json.dumps(result, sort_keys=True, indent=2) + "\n", encoding="utf-8", newline="\n")
    return 0 if result["status"] == "PASS" else 2


if __name__ == "__main__":
    raise SystemExit(main())
