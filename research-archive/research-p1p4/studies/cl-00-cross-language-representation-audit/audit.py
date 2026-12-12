"""CL-00 read-only cross-language representation and trajectory audit."""
from __future__ import annotations

import argparse
import ast
import hashlib
import io
import json
from pathlib import Path
import re
import token
import tokenize
import urllib.request
import zipfile


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def sha_bytes(data):
    return hashlib.sha256(data).hexdigest()


def normalized(data):
    return data.decode("utf-8").replace("\r\n", "\n").replace("\r", "\n").encode("utf-8")


def file_payload(label, files):
    parts = [f"CL-00 {label} cl00-normalized-text-v1\n"]
    for path in sorted(files):
        data = normalized(files[path])
        parts.extend((f"FILE {path} {len(data)}\n", data.decode("utf-8")))
        if not parts[-1].endswith("\n"):
            parts.append("\n")
        parts.append("END FILE\n")
    return "".join(parts).encode("utf-8")


def python_comment_doc_bytes(files):
    total = 0
    for path, raw in files.items():
        if not (path.endswith(".py") or path == "pybuildsys"):
            continue
        text = normalized(raw).decode("utf-8")
        total += sum(len(item.string.encode("utf-8")) for item in tokenize.generate_tokens(io.StringIO(text).readline)
                     if item.type == token.COMMENT)
        tree = ast.parse(text)
        for node in ast.walk(tree):
            if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
                body = getattr(node, "body", [])
                if body and isinstance(body[0], ast.Expr) and isinstance(body[0].value, ast.Constant) and isinstance(body[0].value.value, str):
                    segment = ast.get_source_segment(text, body[0]) or ""
                    total += len(segment.encode("utf-8"))
    return total


def alva_comment_bytes(files):
    total = 0
    for path, raw in files.items():
        if not path.endswith(".alva"):
            continue
        for line in normalized(raw).decode("utf-8").splitlines():
            if ";;" in line:
                total += len(line[line.index(";;"):].encode("utf-8"))
    return total


def alva_forms(text):
    """Return top-level module child fn/type forms with inclusive line ranges."""
    lines = text.splitlines(keepends=True)
    depth = 0
    in_string = False
    escaped = False
    start = None
    key = None
    forms = {}
    for lineno, line in enumerate(lines, 1):
        stripped = line.lstrip()
        if depth == 1 and re.match(r"\((fn|type)\s+[^\s()]+", stripped):
            match = re.match(r"\((fn|type)\s+([^\s()]+)", stripped)
            start, key = lineno, f"{match.group(1)}:{match.group(2)}"
        index = 0
        while index < len(line):
            ch = line[index]
            if not in_string and ch == ";" and index + 1 < len(line) and line[index + 1] == ";":
                break
            if in_string:
                if escaped:
                    escaped = False
                elif ch == "\\":
                    escaped = True
                elif ch == '"':
                    in_string = False
            elif ch == '"':
                in_string = True
            elif ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
            index += 1
        if start is not None and depth == 1:
            forms[key] = (start, lineno)
            start = key = None
    return forms


def python_forms(text):
    forms = {}
    tree = ast.parse(text)
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            forms[f"fn:{node.name}"] = (node.lineno, node.end_lineno)
        elif isinstance(node, ast.ClassDef):
            forms[f"class:{node.name}"] = (node.lineno, node.end_lineno)
    return forms


def slice_payload(language, files, selection):
    parts = [f"CL-00 {language} REFERENCE DEPENDENCY SLICE cl00-normalized-text-v1\n"]
    line_sets = {}
    declarations = []
    for path in sorted(selection):
        text = normalized(files[path]).decode("utf-8")
        lines = text.splitlines(keepends=True)
        forms = alva_forms(text) if language == "ALVA" else python_forms(text)
        line_sets[path] = set()
        parts.append(f"FILE {path}\n")
        for name in selection[path]:
            if name not in forms:
                raise RuntimeError(f"SLICE_DECLARATION_NOT_FOUND:{language}:{path}:{name}")
            start, end = forms[name]
            line_sets[path].update(range(start, end + 1))
            body = "".join(lines[start - 1:end])
            body_bytes = body.encode("utf-8")
            parts.append(f"DECL {name} LINES {start}-{end} BYTES {len(body_bytes)}\n")
            parts.append(body)
            if body and not body.endswith("\n"):
                parts.append("\n")
            parts.append("END DECL\n")
            declarations.append({"path": path, "declaration": name, "start_line": start,
                                 "end_line": end, "loc": end - start + 1,
                                 "utf8_bytes": len(body_bytes)})
        parts.append("END FILE\n")
    payload = "".join(parts).encode("utf-8")
    return payload, line_sets, declarations


def zip_json(zf, name):
    return json.loads(zf.read(name))


def tool_order(name):
    match = re.search(r"tool-(\d+)-(\d+)\.json$", name)
    return tuple(map(int, match.groups()))


def is_accepted_edit(record):
    if record.get("call", {}).get("name") != "edit" or not record.get("response", {}).get("ok"):
        return False
    result = record["response"].get("result")
    return isinstance(result, dict) and (result.get("accepted") is True or "source_revision" in record["response"])


def trajectory(zf, prefix, language, source_paths, relevant_lines, cutoff):
    names = sorted((name for name in zf.namelist() if name.startswith(prefix + "tool-") and name.endswith(".json")), key=tool_order)
    seen = set()
    revisited_distinct = set()
    metrics = {"successful_reads": 0, "successful_source_reads": 0,
               "unique_source_bytes": 0, "duplicate_source_bytes": 0,
               "unique_source_lines": 0, "revisited_source_line_instances": 0,
               "distinct_source_lines_revisited": 0,
               "task_relevant_delivered_bytes": 0, "non_task_relevant_delivered_bytes": 0,
               "non_source_read_bytes": 0, "cutoff": cutoff}
    for name in names:
        record = zip_json(zf, name)
        if cutoff == "first_accepted_edit" and is_accepted_edit(record):
            metrics["cutoff_tool_record"] = Path(name).name
            break
        if record.get("call", {}).get("name") != "read":
            continue
        response = record.get("response", {})
        result = response.get("result")
        if not response.get("ok") or not isinstance(result, dict) or not isinstance(result.get("text"), str):
            continue
        metrics["successful_reads"] += 1
        args = json.loads(record["call"].get("arguments") or "{}")
        path = str(args.get("path", "")).replace("\\", "/")
        chunks = result["text"].splitlines(keepends=True)
        start = result.get("actual_range", {}).get("start_line", args.get("start_line", 1))
        if path not in source_paths:
            metrics["non_source_read_bytes"] += len(result["text"].encode("utf-8"))
            continue
        metrics["successful_source_reads"] += 1
        for offset, chunk in enumerate(chunks):
            coordinate = (path, start + offset)
            size = len(chunk.encode("utf-8"))
            if coordinate in seen:
                metrics["duplicate_source_bytes"] += size
                metrics["revisited_source_line_instances"] += 1
                revisited_distinct.add(coordinate)
            else:
                seen.add(coordinate)
                metrics["unique_source_bytes"] += size
            if start + offset in relevant_lines.get(path, set()):
                metrics["task_relevant_delivered_bytes"] += size
            else:
                metrics["non_task_relevant_delivered_bytes"] += size
    metrics["unique_source_lines"] = len(seen)
    metrics["distinct_source_lines_revisited"] = len(revisited_distinct)
    return metrics


def count_payload(endpoint, key, model, label, payload):
    body = {"model": model, "input": [{"role": "user", "content": [{"type": "input_text", "text": payload.decode("utf-8")}]}],
            "reasoning": {"effort": "high"}, "parallel_tool_calls": False}
    wire = json.dumps(body, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    request = urllib.request.Request(endpoint, data=wire,
        headers={"Authorization": "Bearer " + key, "Content-Type": "application/json"})
    with urllib.request.urlopen(request, timeout=60) as response:
        answer = json.loads(response.read())
    value = answer.get("input_tokens")
    if type(value) is not int or value < 0:
        raise RuntimeError(f"INVALID_INPUT_TOKEN_COUNT:{label}")
    return {"label": label, "payload_utf8_bytes": len(payload), "request_utf8_bytes": len(wire),
            "provider_counted_input_tokens": value, "endpoint": endpoint,
            "cached_input_deducted": False}


def inventory(language, files, semantic_map=None):
    if language == "Python":
        functions = classes = 0
        for path, raw in files.items():
            if path.endswith(".py") or path == "pybuildsys":
                tree = ast.parse(normalized(raw).decode("utf-8"))
                functions += sum(isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) for node in tree.body)
                classes += sum(isinstance(node, ast.ClassDef) for node in tree.body)
        comment_bytes = python_comment_doc_bytes(files)
        types = classes
    else:
        functions = sum(len(module["functions"]) for module in semantic_map["modules"])
        types = sum(len(module["types"]) for module in semantic_map["modules"])
        comment_bytes = alva_comment_bytes(files)
    return {"source_files": len(files), "files": sorted(files),
            "loc": sum(len(normalized(raw).decode("utf-8").splitlines()) for raw in files.values()),
            "utf8_bytes": sum(len(normalized(raw)) for raw in files.values()),
            "top_level_functions": functions, "types_or_classes": types,
            "comment_or_docstring_bytes": comment_bytes}


def ratio(a, b):
    return a / b if b else None


def decision(counts, inventories, slices):
    full_t = ratio(counts["ALVA_FULL"]["provider_counted_input_tokens"], counts["PYTHON_FULL"]["provider_counted_input_tokens"])
    full_b = ratio(inventories["ALVA"]["utf8_bytes"], inventories["Python"]["utf8_bytes"])
    slice_t = ratio(counts["ALVA_SLICE"]["provider_counted_input_tokens"], counts["PYTHON_SLICE"]["provider_counted_input_tokens"])
    slice_b = ratio(slices["ALVA"]["utf8_bytes"], slices["Python"]["utf8_bytes"])
    ratios = {"ALVA_over_Python_full_tokens": full_t, "ALVA_over_Python_full_bytes": full_b,
              "ALVA_over_Python_slice_tokens": slice_t, "ALVA_over_Python_slice_bytes": slice_b}
    if full_t >= 2 and full_b >= 2 and slice_t >= 1.5 and slice_b >= 1.5:
        return "A_REPRESENTATION_BURDEN_MATERIALLY_DIFFERENT", ratios
    if full_t <= .5 and full_b <= .5 and slice_t <= (1 / 1.5) and slice_b <= (1 / 1.5):
        return "A_REPRESENTATION_BURDEN_MATERIALLY_DIFFERENT", ratios
    if all(.8 <= item <= 1.25 for item in (full_t, full_b, slice_t, slice_b)):
        return "B_REPRESENTATION_BURDEN_ROUGHLY_COMPARABLE", ratios
    return "C_INCONCLUSIVE_REPRESENTATION_AUDIT", ratios


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archives", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--count", action="store_true")
    parser.add_argument("--credential-file")
    args = parser.parse_args()
    config = json.loads((HERE / "CONFIG.json").read_text(encoding="utf-8"))
    archives = Path(args.archives).resolve()
    output = Path(args.output).resolve()
    output.mkdir(parents=True, exist_ok=False)

    opened = {}
    for run, binding in config["archive_bindings"].items():
        path = archives / binding["file"]
        if sha_bytes(path.read_bytes()) != binding["sha256"]:
            raise RuntimeError("ARCHIVE_BINDING_MISMATCH:" + run)
        opened[run] = zipfile.ZipFile(path)
    try:
        alva_zip = opened["DEV-04"]
        alva_files = {path: alva_zip.read("source/" + path) for path in config["source_sets"]["ALVA"]}
        py_root = RESEARCH / config["python_baseline"]
        python_files = {path: (py_root / path).read_bytes() for path in config["source_sets"]["Python"]}
        map_path = RESEARCH / config["map_binding"]["path"]
        map_bytes = map_path.read_bytes()
        if sha_bytes(map_bytes) != config["map_binding"]["sha256"] or len(map_bytes) != config["map_binding"]["utf8_bytes"]:
            raise RuntimeError("MAP_BINDING_MISMATCH")
        semantic_map = json.loads(map_bytes)

        full_payloads = {"ALVA": file_payload("ALVA FULL SOURCE", alva_files),
                         "Python": file_payload("PYTHON FULL SOURCE", python_files)}
        slice_payloads, relevant, declarations = {}, {}, {}
        for language, files in (("ALVA", alva_files), ("Python", python_files)):
            value, lines, decls = slice_payload(language, files, config["reference_dependency_slice"][language])
            slice_payloads[language], relevant[language], declarations[language] = value, lines, decls

        inventories = {"ALVA": inventory("ALVA", alva_files, semantic_map),
                       "Python": inventory("Python", python_files)}
        slices = {}
        for language in ("ALVA", "Python"):
            slices[language] = {"files": len(config["reference_dependency_slice"][language]),
                                "file_paths": sorted(config["reference_dependency_slice"][language]),
                                "functions_or_types": len(declarations[language]),
                                "loc": sum(item["loc"] for item in declarations[language]),
                                "utf8_bytes": sum(item["utf8_bytes"] for item in declarations[language]),
                                "normalized_payload_utf8_bytes": len(slice_payloads[language]),
                                "declarations": declarations[language],
                                "analysis_only_never_model_visible": True}
        trajectories = {}
        for run, binding in config["archive_bindings"].items():
            trajectories[run] = trajectory(opened[run], binding["prefix"], binding["language"],
                                           set(config["source_sets"][binding["language"]]),
                                           relevant[binding["language"]], binding["cutoff"])

        actionability = []
        result_paths = {
            "DEV-02": "studies/wf-02-common-dev-02/results/RESULT.json",
            "DEV-03": "studies/wf-02-common-dev-03/results/RESULT.json",
            "DEV-04": "studies/wf-02-common-dev-04/results/RESULT.json",
            "PY-CAL-01": "studies/wf-py-01-python-calibration/results/RESULT.json",
            "PY-CAL-02": "studies/wf-py-02-dehinted-calibration/results/RESULT.json"}
        for run, relative in result_paths.items():
            value = json.loads((RESEARCH / relative).read_text(encoding="utf-8"))
            if run.startswith("DEV"):
                tools = value.get("tool_accounting", value.get("tool_counts", {}))
                first = tools.get("first_edit_request_ordinal")
                pre_tokens = tools.get("actual_cumulative_tokens_before_first_edit", tools.get("actual_total_tokens_before_first_edit"))
                total = value.get("request_and_token_accounting", value.get("actual_usage", {})).get("actual_total_tokens", value.get("actual_usage", {}).get("total_tokens"))
                correctness = value.get("independent_verification", value.get("verification", {})).get("overall")
                condition = value.get("arm")
            else:
                edit = value.get("edits", value.get("first_edit", {}))
                first = edit.get("first_edit_request_ordinal", edit.get("request_ordinal"))
                pre_tokens = edit.get("actual_total_tokens_before_first_edit_request", edit.get("actual_total_tokens_before_request"))
                total = value.get("actual_usage", {}).get("total_tokens")
                correctness = "PASS" if value.get("W02_1", value.get("final_verification", {}).get("W02_1")) == "PASS" else "FAIL"
                condition = value.get("condition")
            actionability.append({"condition": run + ":" + str(condition), "first_edit": first is not None,
                                  "first_edit_ordinal": first, "pre_edit_actual_tokens": pre_tokens,
                                  "pre_edit_source_bytes": (value.get("edits", {}).get("source_payload_bytes_before_first_edit_dispatch")
                                                             if run == "PY-CAL-01" else value.get("first_edit", {}).get("source_payload_bytes_before_dispatch")),
                                  "final_correctness": correctness, "total_tokens": total})

        payloads = {"ALVA_FULL": full_payloads["ALVA"], "ALVA_SLICE": slice_payloads["ALVA"],
                    "DEV04_MAP": map_bytes, "PYTHON_FULL": full_payloads["Python"],
                    "PYTHON_SLICE": slice_payloads["Python"]}
        for label, payload in payloads.items():
            (output / (label + ".payload.txt")).write_bytes(payload)
        counts = {}
        if args.count:
            if not args.credential_file:
                raise RuntimeError("CREDENTIAL_REQUIRED_FOR_COUNT")
            match = re.search(r"sk-[A-Za-z0-9_-]+", Path(args.credential_file).read_text(encoding="utf-8"))
            if not match:
                raise RuntimeError("CREDENTIAL_NOT_FOUND")
            for label in ("ALVA_FULL", "ALVA_SLICE", "DEV04_MAP", "PYTHON_FULL", "PYTHON_SLICE"):
                counts[label] = count_payload(config["input_token_endpoint"], match.group(),
                                              config["model_for_input_counting"], label, payloads[label])
        else:
            counts = {label: {"label": label, "payload_utf8_bytes": len(payload),
                              "provider_counted_input_tokens": None} for label, payload in payloads.items()}

        output_value = {"schema": "alva.cl-00.audit.v1", "research_start_commit": config["research_start_commit"],
                        "application_commit": config["application_commit"],
                        "model_generation_calls": 0, "input_token_counter_calls": 5 if args.count else 0,
                        "provider_counts_complete": args.count, "representation_inventory": inventories,
                        "reference_dependency_slice": slices, "historical_trajectory_accounting": trajectories,
                        "semantic_map_accounting": counts, "actionability": actionability}
        if args.count:
            output_value["decision"], output_value["decision_ratios"] = decision(counts, inventories, slices)
        else:
            output_value["decision"] = "NOT_COMPUTED_WITHOUT_PROVIDER_COUNTS"
        (output / "AUDIT.json").write_text(canonical(output_value), encoding="utf-8", newline="\n")
        manifest = {"schema": "alva.cl-00.payload-manifest.v1", "model_generation_calls": 0,
                    "input_token_counter_calls": 5 if args.count else 0,
                    "files": {path.name: {"sha256": sha_bytes(path.read_bytes()), "utf8_bytes": path.stat().st_size}
                              for path in sorted(output.iterdir())}}
        (output / "OUTPUT-MANIFEST.json").write_text(canonical(manifest), encoding="utf-8", newline="\n")
        print(canonical(output_value))
    finally:
        for zf in opened.values():
            zf.close()


if __name__ == "__main__":
    main()
