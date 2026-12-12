#!/usr/bin/env python3
"""Independent SS3 R1 writer-intention derivation and evaluation.

The derivation reads P0 with T1, and P0 with T2.  It does not import or read
construction code, Tstar, reference, classification, or construction-authored
intent labels while determining the two predicates.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
from collections import Counter
from pathlib import Path


def tokenize(text: str) -> list[str]:
    return re.findall(r'"(?:\\.|[^"\\])*"|[()]|[^\s()]+', text)


def parse_tokens(tokens: list[str], position: int = 0):
    if tokens[position] != "(":
        value = tokens[position]
        return (value[1:-1] if value.startswith('"') else value), position + 1
    result = []
    position += 1
    while tokens[position] != ")":
        value, position = parse_tokens(tokens, position)
        result.append(value)
    return result, position + 1


def parse_file(path: Path):
    value, end = parse_tokens(tokenize(path.read_text(encoding="utf-8")))
    return value


def walk(value):
    if isinstance(value, list):
        yield value
        for child in value:
            yield from walk(child)


def project_features(project: Path) -> dict:
    functions = {}
    module_caps = {}
    record_values = {}
    for path in sorted((project / "src").glob("*.alva")):
        root = parse_file(path)
        module = next(item[1] for item in root if isinstance(item, list) and item and item[0] == "name")
        module_caps[module] = any(isinstance(item, list) and item[:2] == ["cap", "io"] for item in root)
        for item in root:
            if not isinstance(item, list) or not item or item[0] != "fn":
                continue
            name = item[1]
            params = next((part[1:] for part in item if isinstance(part, list) and part and part[0] == "params"), [])
            effect = "io" if any(isinstance(part, list) and part[:2] == ["eff", "io"] for part in item) else "pure"
            pre_form = next((part[1] for part in item if isinstance(part, list) and part and part[0] == "pre"), None)
            pre = None
            if isinstance(pre_form, list) and len(pre_form) == 3 and isinstance(pre_form[2], list) and pre_form[2][0] == "int":
                pre = int(pre_form[2][1])
            body = next((part[1] for part in item if isinstance(part, list) and part and part[0] == "body"), None)
            calls = []
            for form in walk(body):
                if form and form[0] == "call":
                    calls.append({"target": form[1], "arity": len(form) - 2, "args": form[2:]})
                if form and form[0] == "record":
                    for field in form[2:]:
                        if isinstance(field, list) and len(field) == 2 and isinstance(field[1], list) and field[1][0] == "int":
                            record_values[f"{module}.{form[1]}.{field[0]}"] = int(field[1][1])
            functions[f"{module}.{name}"] = {"module": module, "name": name, "params": [param[1] for param in params], "arity": len(params), "effect": effect, "pre": pre, "body": body, "calls": calls}
    features = {"functions": functions, "module_caps": module_caps, "record_values": record_values}
    outputs = {}
    for name, fn in functions.items():
        try:
            outputs[name] = evaluate_function(features, name, [0] * fn["arity"])
        except (KeyError, TypeError, ValueError):
            outputs[name] = None
    features["outputs_at_zero"] = outputs
    return features


def evaluate_expression(features: dict, module: str, expression, env: dict, depth: int = 0):
    if depth > 30 or not isinstance(expression, list) or not expression:
        raise ValueError("unsupported expression")
    op = expression[0]
    if op == "int":
        return int(expression[1])
    if op == "ref":
        return env[expression[1]]
    if op == "+":
        return evaluate_expression(features, module, expression[1], env, depth + 1) + evaluate_expression(features, module, expression[2], env, depth + 1)
    if op == "-":
        return evaluate_expression(features, module, expression[1], env, depth + 1) - evaluate_expression(features, module, expression[2], env, depth + 1)
    if op == "record":
        return {field[0]: evaluate_expression(features, module, field[1], env, depth + 1) for field in expression[2:]}
    if op == "field":
        return evaluate_expression(features, module, expression[1], env, depth + 1)[expression[2]]
    if op == "call":
        target = expression[1] if "." in expression[1] else f"{module}.{expression[1]}"
        args = [evaluate_expression(features, module, value, env, depth + 1) for value in expression[2:]]
        return evaluate_function(features, target, args, depth + 1)
    raise ValueError(f"unsupported expression {op}")


def evaluate_function(features: dict, name: str, args: list, depth: int = 0):
    fn = features["functions"][name]
    if len(args) != fn["arity"]:
        raise ValueError("arity mismatch")
    return evaluate_expression(features, fn["module"], fn["body"], dict(zip(fn["params"], args)), depth + 1)


def body_ints(fn: dict) -> Counter:
    return Counter(int(form[1]) for form in walk(fn["body"]) if form and form[0] == "int")


def changed_leaf(before: dict, after: dict) -> list[str]:
    common = set(before["functions"]) & set(after["functions"])
    changed = [name for name in sorted(common) if before["functions"][name]["body"] != after["functions"][name]["body"]]
    leaves = [name for name in changed if not before["functions"][name]["calls"] and not after["functions"][name]["calls"]]
    return leaves or changed


def derive_intent(before: dict, after: dict) -> list[dict]:
    predicates = []
    for field in sorted(set(before["record_values"]) | set(after["record_values"])):
        if before["record_values"].get(field) != after["record_values"].get(field):
            predicates.append({"kind": "record_field_value", "field": field, "old": before["record_values"].get(field), "new": after["record_values"].get(field)})
    removed = sorted(set(before["functions"]) - set(after["functions"]))
    added = sorted(set(after["functions"]) - set(before["functions"]))
    if len(removed) == len(added) == 1:
        predicates.append({"kind": "rename", "old": removed[0], "new": added[0]})
    common = sorted(set(before["functions"]) & set(after["functions"]))
    for name in common:
        left, right = before["functions"][name], after["functions"][name]
        if left["arity"] != right["arity"]:
            predicates.append({"kind": "signature", "function": name, "old": left["arity"], "new": right["arity"]})
        if left["effect"] != right["effect"]:
            predicates.append({"kind": "effect", "function": name, "old": left["effect"], "new": right["effect"]})
        if left["pre"] != right["pre"]:
            predicates.append({"kind": "precondition", "function": name, "old": left["pre"], "new": right["pre"]})
    if not predicates:
        leaves = changed_leaf(before, after)
        if len(leaves) == 1:
            name = leaves[0]
            additions = body_ints(after["functions"][name]) - body_ints(before["functions"][name])
            if additions and name == "demo.logic.compute" and len(additions) == 1:
                value = next(iter(additions.elements()))
                predicates.append({"kind": "additive_contribution", "function": name, "value": value})
            else:
                predicates.append({"kind": "function_output", "function": name, "old": before["outputs_at_zero"][name], "new": after["outputs_at_zero"][name]})
        else:
            app = "demo.app.run"
            if app in common and before["functions"][app]["body"] != after["functions"][app]["body"]:
                old_call, new_call = before["functions"][app]["calls"][0], after["functions"][app]["calls"][0]
                predicates.append({"kind": "caller_argument", "function": app, "target": new_call["target"], "old_args": old_call["args"], "new_args": new_call["args"]})
    if not predicates:
        raise ValueError("HOLD_SS3_V2_R1_INTENTION_DERIVATION_UNRESOLVED")
    return predicates


def literal_arg(value):
    return int(value[1]) if isinstance(value, list) and value and value[0] == "int" else None


def evaluate_intent(features: dict, predicates: list[dict], aliases: dict[str, str] | None = None) -> bool:
    aliases = aliases or {}
    for predicate in predicates:
        kind = predicate["kind"]
        if kind == "record_field_value" and features["record_values"].get(predicate["field"]) != predicate["new"]:
            return False
        if kind == "rename":
            if predicate["new"] not in features["functions"] or predicate["old"] in features["functions"]:
                return False
            if any(call["target"].endswith(predicate["old"].rsplit(".", 1)[-1]) for fn in features["functions"].values() for call in fn["calls"]):
                return False
        if kind == "signature":
            fn = features["functions"].get(predicate["function"])
            if not fn or fn["arity"] != predicate["new"]:
                return False
            short = predicate["function"].rsplit(".", 1)[-1]
            if any(call["arity"] != predicate["new"] for item in features["functions"].values() for call in item["calls"] if call["target"].endswith(short)):
                return False
        if kind == "effect":
            fn = features["functions"].get(predicate["function"])
            if not fn or fn["effect"] != predicate["new"]:
                return False
            if predicate["new"] == "io" and not features["module_caps"].get(fn["module"]):
                return False
        if kind == "precondition":
            fn = features["functions"].get(predicate["function"])
            if not fn or fn["pre"] != predicate["new"]:
                return False
        if kind == "function_output":
            name = predicate["function"] if predicate["function"] in features["outputs_at_zero"] else aliases.get(predicate["function"], predicate["function"])
            if name not in features["outputs_at_zero"] or features["outputs_at_zero"][name] != predicate["new"]:
                return False
        if kind == "additive_contribution":
            fn = features["functions"].get(predicate["function"])
            if not fn or body_ints(fn)[predicate["value"]] < 1:
                return False
        if kind == "caller_argument":
            fn = features["functions"].get(predicate["function"])
            if not fn or not fn["calls"]:
                return False
            observed = [literal_arg(item) for item in fn["calls"][0]["args"]]
            expected = [literal_arg(item) for item in predicate["new_args"]]
            if observed[:len(expected)] != expected:
                return False
    return True


def tree_sha(project: Path) -> str:
    rows = [{"path": path.relative_to(project).as_posix(), "sha256": hashlib.sha256(path.read_bytes()).hexdigest()} for path in sorted(project.rglob("*")) if path.is_file()]
    return hashlib.sha256(json.dumps(rows, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


def build(candidate: Path) -> dict:
    p0 = project_features(candidate / "P0")
    t1 = project_features(candidate / "T1")
    t2 = project_features(candidate / "T2")
    i1 = derive_intent(p0, t1)
    i2 = derive_intent(p0, t2)
    rename = next((item for item in i1 if item["kind"] == "rename"), None)
    aliases = {rename["old"]: rename["new"]} if rename else {}
    states = {}
    for label in ("P0", "T1", "T2", "T1_T2", "T2_T1", "Tstar"):
        features = project_features(candidate / label)
        states[label] = {"I1": evaluate_intent(features, i1), "I2": evaluate_intent(features, i2, aliases), "canonical_sha256": tree_sha(candidate / label)}
    commutes = states["T1_T2"]["canonical_sha256"] == states["T2_T1"]["canonical_sha256"] == states["Tstar"]["canonical_sha256"]
    classification = "COMMUTES" if commutes else "CONFLICTS"
    return {"schema_version": "ss3-v2-r1-independent-intention-oracle-v1", "I1": i1, "I2": i2, "logical_aliases": aliases, "state_evaluations": states, "classification": classification, "construction_builder_imported": False, "Tstar_read_during_intention_derivation": False, "reference_read": False, "conflict_truth_read_during_derivation": False}


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    record = build(args.candidate)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes((json.dumps(record, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
