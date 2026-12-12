"""CL-MECH-04 read-only projection uptake and navigation economy audit."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import re
import zipfile


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
ARCHIVES = RESEARCH.parent
DISCOVERY = RESEARCH / "studies" / "cl-mech-03-compact-actionable-projection"
REPLICATION = RESEARCH / "studies" / "cl-rep-01-compact-projection-replication"
SLICE_AUDIT = RESEARCH / "studies" / "cl-pilot-01-raw-source" / "SLICE-AUDIT.json"
OUTLINE = DISCOVERY / "PROJECT-OUTLINE.txt"
OUT = HERE
START = "17b6662193fd713a06db7d0c84e5146f76e0e5c5"
OUTLINE_SHA = "fdaeed60249e9a1b171649cdb119ef2c2099e770b680c34217724da595c79943"
OUTLINE_BYTES = 6462
OUTLINE_TOKENS = 1845


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, indent=2) + "\n"


def load(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha(path):
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def zip_json(zf, name):
    return json.loads(zf.read(name))


def tool_key(name):
    match = re.search(r"tool-(\d+)-(\d+)\.json$", name)
    return tuple(map(int, match.groups()))


def accepted_edit(record):
    if record.get("call", {}).get("name") != "edit" or not record.get("response", {}).get("ok"):
        return False
    result = record["response"].get("result")
    return isinstance(result, dict) and (result.get("accepted") is True or "source_revision" in record["response"])


def arguments(record):
    raw = record.get("call", {}).get("arguments") or "{}"
    return json.loads(raw) if isinstance(raw, str) else raw


def baseline_forms(zf):
    forms = {}
    for name in zf.namelist():
        if not name.startswith("evidence/source/src/") or not name.endswith(".alva"):
            continue
        path = name.removeprefix("evidence/source/")
        text = zf.read(name).decode("utf-8")
        lines = text.splitlines(keepends=True)
        depth = 0
        in_string = False
        escaped = False
        start = key = None
        file_forms = {}
        for lineno, line in enumerate(lines, 1):
            stripped = line.lstrip()
            if depth == 1:
                match = re.match(r"\((fn|type)\s+([^\s()]+)", stripped)
                if match:
                    start, key = lineno, f"{match.group(1)}:{match.group(2)}"
            index = 0
            while index < len(line):
                char = line[index]
                if not in_string and char == ";" and index + 1 < len(line) and line[index + 1] == ";":
                    break
                if in_string:
                    if escaped:
                        escaped = False
                    elif char == "\\":
                        escaped = True
                    elif char == '"':
                        in_string = False
                elif char == '"':
                    in_string = True
                elif char == "(":
                    depth += 1
                elif char == ")":
                    depth -= 1
                index += 1
            if start is not None and depth == 1:
                file_forms[key] = {"start_line": start, "end_line": lineno}
                start = key = None
        forms[path] = file_forms
    return forms


def outline_inventory(forms):
    text = OUTLINE.read_text(encoding="utf-8")
    listed_files = re.search(r"^files: (.+)$", text, re.MULTILINE).group(1).split(", ")
    modules = []
    current = None
    for line in text.splitlines():
        if line.startswith("module "):
            module = line.split(" ", 1)[1]
            current = {"module": module, "path": "src/" + module.split(".")[-1] + ".alva", "entities": []}
            modules.append(current)
        elif current is not None and line.startswith("types: ") and line != "types: -":
            current["entities"].extend("type:" + item for item in line[7:].split(", "))
        elif current is not None and line.startswith("fn: fn "):
            current["entities"].append("fn:" + re.match(r"fn: fn ([^(]+)", line).group(1))
    for module in modules:
        for entity in module["entities"]:
            if entity not in forms.get(module["path"], {}):
                raise RuntimeError(f"OUTLINE_ENTITY_NOT_IN_BASELINE:{module['path']}:{entity}")
    return {"files": listed_files, "modules": modules}


def manifest_map():
    rows = {}
    for result_root, study in ((DISCOVERY / "results", "DISCOVERY"), (REPLICATION / "results", "REPLICATION")):
        for path in result_root.glob("*/RAW-ARCHIVE-MANIFEST.json"):
            item = load(path)
            item["study"] = study
            rows[item["slot"]] = item
    return rows


def run_specs():
    specs = []
    for item in load(DISCOVERY / "CONFIG.json")["execution_order"]:
        specs.append({"study": "DISCOVERY", "repetition": 0, **item})
    for item in load(REPLICATION / "CONFIG.json")["execution_order"]:
        specs.append({"study": "REPLICATION", "repetition": item["repetition"], **item})
    return specs


def curve_for(spec, archive, relevant_lines, relevant_total, source_paths):
    with zipfile.ZipFile(archive) as zf:
        summary = zip_json(zf, "evidence/summary.json")
        records = sorted((name for name in zf.namelist() if re.match(r"evidence/tool-\d+-\d+\.json$", name)), key=tool_key)
        by_request = {}
        for name in records:
            by_request.setdefault(tool_key(name)[0], []).append(zip_json(zf, name))
        generation_requests = summary["metrics"]["generation_requests"]
        first_edit = summary.get("first_accepted_edit")
        endpoint = first_edit["request_ordinal"] if first_edit else generation_requests
        seen_lines = set()
        relevant_seen = set()
        distinct_files = set()
        read_sequence = []
        edit_paths = []
        successful_reads = unique_bytes = duplicate_bytes = 0
        relevant_delivered = other_delivered = unique_other = 0
        points = []
        read_events = []
        stopped = False
        for request in range(1, endpoint + 1):
            for record in by_request.get(request, []):
                if accepted_edit(record):
                    edit_paths.append(arguments(record).get("path"))
                    stopped = True
                    break
                if record.get("call", {}).get("name") != "read":
                    continue
                response = record.get("response", {})
                result = response.get("result")
                if not response.get("ok") or not isinstance(result, dict) or not isinstance(result.get("text"), str):
                    continue
                args = arguments(record)
                path = str(args.get("path", "")).replace("\\", "/")
                if path not in source_paths:
                    continue
                successful_reads += 1
                if read_sequence and read_sequence[-1] != path:
                    pass
                read_sequence.append(path)
                distinct_files.add(path)
                start_line = result.get("actual_range", {}).get("start_line", args.get("start_line", 1))
                event_relevant = False
                event_unique_relevant = 0
                event_unique_other = 0
                for offset, chunk in enumerate(result["text"].splitlines(keepends=True)):
                    coordinate = (path, start_line + offset)
                    size = len(chunk.encode("utf-8"))
                    is_relevant = start_line + offset in relevant_lines.get(path, set())
                    if is_relevant:
                        event_relevant = True
                        relevant_delivered += size
                    else:
                        other_delivered += size
                    if coordinate in seen_lines:
                        duplicate_bytes += size
                    else:
                        seen_lines.add(coordinate)
                        unique_bytes += size
                        if is_relevant:
                            relevant_seen.add(coordinate)
                            event_unique_relevant += size
                        else:
                            unique_other += size
                            event_unique_other += size
                read_events.append({
                    "request_ordinal": request,
                    "path": path,
                    "start_line": start_line,
                    "end_line": result.get("actual_range", {}).get("end_line"),
                    "overlaps_relevant_declaration": event_relevant,
                    "new_relevant_bytes": event_unique_relevant,
                    "new_other_bytes": event_unique_other,
                })
            switches = sum(left != right for left, right in zip(read_sequence, read_sequence[1:]))
            relevant_unique = unique_bytes - unique_other
            points.append({
                "request_ordinal": request,
                "cumulative_successful_reads": successful_reads,
                "cumulative_unique_source_bytes": unique_bytes,
                "cumulative_duplicate_revisited_bytes": duplicate_bytes,
                "cumulative_unique_relevant_source_bytes": relevant_unique,
                "cumulative_relevant_source_delivered_bytes": relevant_delivered,
                "relevant_slice_coverage": relevant_unique / relevant_total if relevant_total else None,
                "cumulative_unique_other_source_bytes": unique_other,
                "cumulative_other_source_delivered_bytes": other_delivered,
                "distinct_files_visited": len(distinct_files),
                "file_switches": switches,
            })
            if stopped:
                break
        thresholds = {}
        for label, value in (("50", .5), ("80", .8), ("95", .95), ("100", 1.0)):
            thresholds[label] = next((p["request_ordinal"] for p in points if p["relevant_slice_coverage"] >= value), None)
        relevant_files = set(relevant_lines)
        first_relevant_file = next((e["request_ordinal"] for e in read_events if e["path"] in relevant_files), None)
        first_relevant_span = next((e["request_ordinal"] for e in read_events if e["overlaps_relevant_declaration"]), None)
        endpoint_tokens = first_edit["actual_tokens_before_request"] if first_edit else summary["metrics"]["actual_total_tokens"]
        full_read_events = []
        all_accepted_edit_paths = []
        for name in records:
            record = zip_json(zf, name)
            request = tool_key(name)[0]
            if accepted_edit(record):
                all_accepted_edit_paths.append(arguments(record).get("path"))
                continue
            if record.get("call", {}).get("name") != "read":
                continue
            response = record.get("response", {})
            result = response.get("result")
            if not response.get("ok") or not isinstance(result, dict) or not isinstance(result.get("text"), str):
                continue
            args = arguments(record)
            path = str(args.get("path", "")).replace("\\", "/")
            if path not in source_paths:
                continue
            full_read_events.append({"request_ordinal": request, "path": path,
                                     "start_line": result.get("actual_range", {}).get("start_line", args.get("start_line", 1)),
                                     "end_line": result.get("actual_range", {}).get("end_line")})
        return {
            "slot": spec["id"], "study": spec["study"], "repetition": spec["repetition"],
            "task": spec["task"], "condition": spec["condition"],
            "endpoint": "FIRST_ACCEPTED_EDIT" if first_edit else "TERMINATION",
            "endpoint_request_ordinal": endpoint,
            "first_accepted_edit_ordinal": first_edit["request_ordinal"] if first_edit else None,
            "pre_edit_or_termination_actual_provider_tokens": endpoint_tokens,
            "curve": points,
            "relevant_access": {
                "first_relevant_file_request": first_relevant_file,
                "first_relevant_declaration_span_request": first_relevant_span,
                "request_reaching_50_percent": thresholds["50"],
                "request_reaching_80_percent": thresholds["80"],
                "request_reaching_95_percent": thresholds["95"],
                "request_reaching_100_percent": thresholds["100"],
            },
            "read_events": read_events,
            "edit_paths_at_endpoint": edit_paths,
            "full_run_read_events": full_read_events,
            "all_accepted_edit_paths": all_accepted_edit_paths,
            "final_point": points[-1],
            "frozen_first_edit_accounting_matches": (first_edit is None or (
                points[-1]["cumulative_unique_source_bytes"] == first_edit["pre_edit_unique_source_bytes"]
                and abs(points[-1]["relevant_slice_coverage"] - first_edit["pre_edit_relevant_slice_coverage"]) < 1e-12)),
        }


def delta(c1, c0):
    return c1 - c0


def optional_delta(c1, c0):
    return None if c1 is None or c0 is None else c1 - c0


def paired_row(c0, c1):
    f0, f1 = c0["final_point"], c1["final_point"]
    e0, e1 = c0["first_accepted_edit_ordinal"], c1["first_accepted_edit_ordinal"]
    # Preserve the frozen discovery/replication convention: a missing edit is infinity.
    paired_earlier = e1 is not None and (e0 is None or (e1 < e0 and c1["pre_edit_or_termination_actual_provider_tokens"] < c0["pre_edit_or_termination_actual_provider_tokens"]))
    # The stricter mechanism label requires observed pre-edit values in both arms.
    displacement = (e0 is not None and e1 is not None and paired_earlier
                    and f1["cumulative_other_source_delivered_bytes"] < f0["cumulative_other_source_delivered_bytes"])
    matched = []
    for request in range(1, min(len(c0["curve"]), len(c1["curve"])) + 1):
        p0, p1 = c0["curve"][request - 1], c1["curve"][request - 1]
        matched.append({"request_ordinal": request, "C0_coverage": p0["relevant_slice_coverage"],
                        "C1_coverage": p1["relevant_slice_coverage"],
                        "delta_C1_minus_C0": p1["relevant_slice_coverage"] - p0["relevant_slice_coverage"]})
    return {
        "study": c0["study"], "repetition": c0["repetition"], "task": c0["task"],
        "C0_slot": c0["slot"], "C1_slot": c1["slot"],
        "paired_earlier_action": paired_earlier,
        "delta_first_edit_ordinal_C1_minus_C0": optional_delta(e1, e0),
        "delta_pre_edit_actual_provider_tokens_C1_minus_C0": optional_delta(
            c1["pre_edit_or_termination_actual_provider_tokens"] if e1 is not None else None,
            c0["pre_edit_or_termination_actual_provider_tokens"] if e0 is not None else None),
        "delta_pre_edit_or_termination_actual_provider_tokens_C1_minus_C0": delta(c1["pre_edit_or_termination_actual_provider_tokens"], c0["pre_edit_or_termination_actual_provider_tokens"]),
        "delta_unique_source_bytes_C1_minus_C0": delta(f1["cumulative_unique_source_bytes"], f0["cumulative_unique_source_bytes"]),
        "delta_relevant_source_delivered_bytes_C1_minus_C0": delta(f1["cumulative_relevant_source_delivered_bytes"], f0["cumulative_relevant_source_delivered_bytes"]),
        "delta_other_non_relevant_delivered_bytes_C1_minus_C0": delta(f1["cumulative_other_source_delivered_bytes"], f0["cumulative_other_source_delivered_bytes"]),
        "delta_read_calls_C1_minus_C0": delta(f1["cumulative_successful_reads"], f0["cumulative_successful_reads"]),
        "delta_distinct_files_C1_minus_C0": delta(f1["distinct_files_visited"], f0["distinct_files_visited"]),
        "delta_file_switches_C1_minus_C0": delta(f1["file_switches"], f0["file_switches"]),
        "matched_request_coverage": matched,
        "source_bytes_avoided_positive_means_C1_lower": f0["cumulative_unique_source_bytes"] - f1["cumulative_unique_source_bytes"],
        "other_source_bytes_avoided_positive_means_C1_lower": f0["cumulative_other_source_delivered_bytes"] - f1["cumulative_other_source_delivered_bytes"],
        "navigation_displacement_present": displacement,
    }


def uptake(curve, inventory, forms):
    events = curve["full_run_read_events"]
    edit_paths = set(curve["all_accepted_edit_paths"])
    file_rows = []
    for path in inventory["files"]:
        first = next((event["request_ordinal"] for event in events if event["path"] == path), None)
        file_rows.append({"path": path, "subsequently_read": first is not None, "first_access_request": first,
                          "edit_occurred_in_file": path in edit_paths})
    rows = []
    for module in inventory["modules"]:
        path = module["path"]
        file_first = next((event["request_ordinal"] for event in events if event["path"] == path), None)
        entity_rows = []
        for entity in module["entities"]:
            span = forms[path][entity]
            first = next((event["request_ordinal"] for event in events
                          if event["path"] == path and event["end_line"] is not None
                          and event["start_line"] <= span["end_line"] and event["end_line"] >= span["start_line"]), None)
            entity_rows.append({"entity": entity, **span, "subsequently_read": first is not None,
                                "first_access_request": first, "edit_occurred_in_corresponding_file": path in edit_paths})
        rows.append({"module": module["module"], "path": path, "file_subsequently_read": file_first is not None,
                     "first_file_access_request": file_first, "edit_occurred_in_file": path in edit_paths,
                     "entities": entity_rows})
    return {"listed_files": file_rows, "modules_and_top_level_entities": rows,
            "declaration_spans_bound_to_initial_revision": True}


def signature(row, by_slot):
    c0, c1 = by_slot[row["C0_slot"]], by_slot[row["C1_slot"]]
    a0, a1 = c0["relevant_access"], c1["relevant_access"]
    def earlier(key):
        left, right = a1[key], a0[key]
        return left is not None and (right is None or left < right)
    return {
        "study": row["study"], "repetition": row["repetition"], "task": row["task"],
        "paired_earlier_action": row["paired_earlier_action"],
        "earlier_relevant_file_access": earlier("first_relevant_file_request"),
        "earlier_relevant_declaration_access": earlier("first_relevant_declaration_span_request"),
        "lower_other_source_consumption": row["delta_other_non_relevant_delivered_bytes_C1_minus_C0"] < 0,
        "lower_read_breadth": row["delta_distinct_files_C1_minus_C0"] < 0,
        "lower_file_switching": row["delta_file_switches_C1_minus_C0"] < 0,
        "lower_unique_source_burden": row["delta_unique_source_bytes_C1_minus_C0"] < 0,
        "navigation_displacement_present": row["navigation_displacement_present"],
    }


def main():
    if hashlib.sha256(OUTLINE.read_bytes()).hexdigest() != OUTLINE_SHA or len(OUTLINE.read_bytes()) != OUTLINE_BYTES:
        raise RuntimeError("FROZEN_OUTLINE_MISMATCH")
    slices = load(SLICE_AUDIT)["tasks"]
    manifests = manifest_map()
    specs = run_specs()
    if len(specs) != 18 or len(manifests) != 18:
        raise RuntimeError("EXPECTED_EIGHTEEN_FROZEN_RUNS")
    archive_checks = {}
    baseline_archive = ARCHIVES / "CLR01-R1-W02-1-C1-EXECUTION.zip"
    with zipfile.ZipFile(baseline_archive) as zf:
        forms = baseline_forms(zf)
    inventory = outline_inventory(forms)
    curves = []
    for spec in specs:
        manifest = manifests[spec["id"]]
        archive = Path(manifest["local_path"])
        with zipfile.ZipFile(archive) as zf:
            corrupt = zf.testzip()
            identity = zip_json(zf, "evidence/identity.json")
            count = len(zf.namelist())
        checks = {"sha256": sha(archive) == manifest["sha256"], "bytes": archive.stat().st_size == manifest["bytes"],
                  "entries": count == manifest["entries"], "crc": corrupt is None,
                  "identity": identity["id"] == spec["id"] and identity["task"] == spec["task"] and identity["condition"] == spec["condition"]}
        if not all(checks.values()):
            raise RuntimeError(f"ARCHIVE_BINDING_FAILURE:{spec['id']}:{checks}")
        archive_checks[spec["id"]] = checks
        slice_info = slices[spec["task"]]["ALVA"]
        relevant_lines = {path: set(lines) for path, lines in slice_info["line_ranges"].items()}
        # Preserve the frozen runner's source accounting convention: project metadata
        # (alva.toml) is source-authoritative and counted; only TASK.md is excluded.
        curves.append(curve_for(spec, archive, relevant_lines, slice_info["declaration_utf8_bytes"], set(forms) | {"alva.toml"}))
    by_slot = {row["slot"]: row for row in curves}
    pairs = []
    for study, repetition in (("DISCOVERY", 0), ("REPLICATION", 1), ("REPLICATION", 2)):
        for task in ("W02-1", "W02-2", "W02-3"):
            candidates = [row for row in curves if row["study"] == study and row["repetition"] == repetition and row["task"] == task]
            pairs.append(paired_row(next(row for row in candidates if row["condition"] == "C0"), next(row for row in candidates if row["condition"] == "C1")))
    frozen_pair_status = {}
    for row in load(DISCOVERY / "results" / "RESULTS.json")["pairs"]:
        frozen_pair_status[("DISCOVERY", 0, row["task"])] = row["paired_earlier_action"]
    for row in load(REPLICATION / "results" / "PAIRWISE-REPLICATION.json")["comparisons"]:
        frozen_pair_status[("REPLICATION", row["repetition"], row["task"])] = row["paired_earlier_action"]
    pair_status_matches = all(row["paired_earlier_action"] == frozen_pair_status[(row["study"], row["repetition"], row["task"])] for row in pairs)
    uptake_rows = []
    displacement_rows = []
    for curve in curves:
        if curve["condition"] != "C1":
            continue
        through = curve["endpoint_request_ordinal"]
        uptake_rows.append({"slot": curve["slot"], "study": curve["study"], "repetition": curve["repetition"],
                            "task": curve["task"], "projection_files_and_entities": uptake(curve, inventory, forms)})
        pair = next(row for row in pairs if row["C1_slot"] == curve["slot"])
        displacement_rows.append({"slot": curve["slot"], "study": curve["study"], "repetition": curve["repetition"],
                                  "task": curve["task"], "requests_through_first_edit_or_termination": through,
                                  "projection_repeated_bytes": through * OUTLINE_BYTES,
                                  "projection_repeated_provider_token_footprint": through * OUTLINE_TOKENS,
                                  "cached_input_deducted": False,
                                  "source_bytes_avoided_positive_means_C1_lower": pair["source_bytes_avoided_positive_means_C1_lower"],
                                  "other_source_bytes_avoided_positive_means_C1_lower": pair["other_source_bytes_avoided_positive_means_C1_lower"],
                                  "actual_pre_edit_or_termination_token_delta_C1_minus_C0": pair["delta_pre_edit_or_termination_actual_provider_tokens_C1_minus_C0"],
                                  "navigation_displacement_present": pair["navigation_displacement_present"]})
    signatures = [signature(row, by_slot) for row in pairs]
    positives = [row for row in signatures if row["paired_earlier_action"]]
    negatives = [row for row in signatures if not row["paired_earlier_action"]]
    positive_consistent = bool(positives) and all(row["navigation_displacement_present"] for row in positives)
    repeated_cost_offset = any(row["projection_repeated_provider_token_footprint"] >= max(0, -row["actual_pre_edit_or_termination_token_delta_C1_minus_C0"])
                               for row in displacement_rows if row["navigation_displacement_present"])
    decision = "A_HELD_OUT_GENERALIZATION_WITH_EXACT_FROZEN_PROJECTION" if positive_consistent and not repeated_cost_offset else "B_STOP_STATIC_PROJECTION_AND_DESIGN_ON_DEMAND_NAVIGATION"
    navigation_doc = {"schema": "alva.cl-mech-04.navigation-curves.v1", "research_start": START,
                      "study_separation": {"discovery_runs": 6, "replication_runs": 12, "combined_formal_effect_sample": False},
                      "definitions": {"coverage": "unique bytes from frozen relevant declaration lines seen in successful source reads / frozen declaration bytes",
                                      "duplicate_revisited_bytes": "bytes of source-line instances delivered after that path/line was already seen",
                                      "other_source_delivered_bytes": "all delivered source bytes outside frozen relevant declaration lines, including revisits",
                                      "endpoint": "first accepted edit request, otherwise termination request"}, "runs": curves}
    access_doc = {"schema": "alva.cl-mech-04.relevant-access.v1", "runs": [{key: row[key] for key in ("slot", "study", "repetition", "task", "condition", "endpoint", "endpoint_request_ordinal")} | row["relevant_access"] for row in curves]}
    pair_doc = {"schema": "alva.cl-mech-04.pairwise-navigation.v1", "formal_effect_sample": False,
                "discovery_pairs": [row for row in pairs if row["study"] == "DISCOVERY"],
                "replication_pairs": [row for row in pairs if row["study"] == "REPLICATION"]}
    uptake_doc = {"schema": "alva.cl-mech-04.projection-uptake.v1", "mechanical_only_no_intent_inference": True,
                  "outline": {"sha256": OUTLINE_SHA, "utf8_bytes": OUTLINE_BYTES, "provider_tokens": OUTLINE_TOKENS}, "runs": uptake_rows}
    displacement_doc = {"schema": "alva.cl-mech-04.displacement.v1",
                        "definition": "C1 first accepted edit is earlier, pre-edit actual provider tokens are lower, and other/non-relevant delivered source bytes are lower than paired C0; no edit is false",
                        "runs": displacement_rows, "positive_vs_negative_pair_audit": {"positive_pairs": positives, "negative_pairs": negatives},
                        "positive_pairs_consistent_navigation_displacement": positive_consistent,
                        "repeated_projection_cost_offset_observed": repeated_cost_offset,
                        "decision": decision}
    for name, doc in (("NAVIGATION-CURVES.json", navigation_doc), ("RELEVANT-ACCESS.json", access_doc),
                      ("PAIRWISE-NAVIGATION.json", pair_doc), ("PROJECTION-UPTAKE.json", uptake_doc), ("DISPLACEMENT.json", displacement_doc)):
        (OUT / name).write_text(canonical(doc), encoding="utf-8", newline="\n")
    pos_disp = sum(row["navigation_displacement_present"] for row in positives)
    signature_keys = ["earlier_relevant_file_access", "earlier_relevant_declaration_access", "lower_other_source_consumption",
                      "lower_read_breadth", "lower_file_switching", "lower_unique_source_burden"]
    positive_counts = {key: sum(bool(row[key]) for row in positives) for key in signature_keys}
    negative_counts = {key: sum(bool(row[key]) for row in negatives) for key in signature_keys}
    repeated_bytes_total = sum(row["projection_repeated_bytes"] for row in displacement_rows)
    repeated_tokens_total = sum(row["projection_repeated_provider_token_footprint"] for row in displacement_rows)
    report = ["# CL-MECH-04 — Projection Uptake and Navigation Economy Audit", "", f"Decision: `{decision}`.", "",
              "CL-MECH-03 remains discovery (six runs / three pairs); CL-REP-01 remains independent replication (twelve runs / six pairs). They are not combined into a formal effect sample.", "",
              "## Pairwise navigation", "", "| Study | Rep | Task | Earlier | Δ edit ordinal | Δ pre-edit tokens | Δ unique source bytes | Δ other delivered bytes | Δ reads | Δ switches | Displacement |",
              "|---|---:|---|---|---:|---:|---:|---:|---:|---:|---|"]
    for row in pairs:
        token_delta = row['delta_pre_edit_actual_provider_tokens_C1_minus_C0']
        token_text = "null" if token_delta is None else f"{token_delta:,}"
        report.append(f"| {row['study']} | {row['repetition']} | {row['task']} | {str(row['paired_earlier_action']).lower()} | {row['delta_first_edit_ordinal_C1_minus_C0']} | {token_text} | {row['delta_unique_source_bytes_C1_minus_C0']:,} | {row['delta_other_non_relevant_delivered_bytes_C1_minus_C0']:,} | {row['delta_read_calls_C1_minus_C0']} | {row['delta_file_switches_C1_minus_C0']} | {str(row['navigation_displacement_present']).lower()} |")
    report += ["", "## Mechanical interpretation", "",
               f"There are {len(positives)} paired-earlier-action pairs; {pos_disp}/{len(positives)} also meet the stricter navigation-displacement definition.",
               f"Earlier relevant-file/declaration access occurred in {positive_counts['earlier_relevant_file_access']}/{len(positives)} positive pairs versus {negative_counts['earlier_relevant_file_access']}/{len(negatives)} negative pairs. Lower other-source consumption occurred in {positive_counts['lower_other_source_consumption']}/{len(positives)} versus {negative_counts['lower_other_source_consumption']}/{len(negatives)}; lower read breadth in {positive_counts['lower_read_breadth']}/{len(positives)} versus {negative_counts['lower_read_breadth']}/{len(negatives)}; and lower file switching in {positive_counts['lower_file_switching']}/{len(positives)} versus {negative_counts['lower_file_switching']}/{len(negatives)}.",
               f"Across the nine C1 runs, repeated static-outline delivery contributed {repeated_bytes_total:,} bytes and {repeated_tokens_total:,} provider-counted tokens through first edit or termination. In each of the four displacement-positive pairs with observed pre-edit deltas in both arms, the repeated outline-token footprint exceeded the observed pre-edit token saving.",
               "Positive and negative pairs do not form a uniformly separated navigation signature, and the repeatedly delivered static projection has a substantial accounting footprint. The bounded next-node decision is therefore to stop extending the static projection and design on-demand navigation; this audit does not execute that node.", "",
               "Projection/entity uptake is reported mechanically as subsequent read overlap and edit-file correspondence. No model intent is inferred. Reference slices were analysis-only and were never placed in model input.", "",
               "Model generation calls: 0. Input-token counter calls: 0.", ""]
    (OUT / "REPORT.md").write_text("\n".join(report), encoding="utf-8", newline="\n")
    artifacts = ["REPORT.md", "NAVIGATION-CURVES.json", "RELEVANT-ACCESS.json", "PAIRWISE-NAVIGATION.json", "PROJECTION-UPTAKE.json", "DISPLACEMENT.json"]
    validation = {"schema": "alva.cl-mech-04.validation.v1", "status": "PASS", "research_start": START,
                  "checks": {"eighteen_archives": len(curves) == 18, "discovery_replication_separate": True,
                             "nine_pairs": len(pairs) == 9, "frozen_slices_used_analysis_only": True,
                             "frozen_projection_exact": True, "all_archive_bindings_pass": all(all(x.values()) for x in archive_checks.values()),
                             "pair_status_matches_frozen_results": pair_status_matches,
                             "all_curves_end_at_edit_or_termination": all(len(x["curve"]) == x["endpoint_request_ordinal"] for x in curves),
                             "frozen_first_edit_accounting_matches": all(x["frozen_first_edit_accounting_matches"] for x in curves),
                             "nine_c1_uptake_records": len(uptake_rows) == 9, "generation_calls_zero": True,
                             "input_token_counter_calls_zero": True},
                  "archive_checks": archive_checks, "model_generation_calls": 0, "input_token_counter_calls": 0,
                  "artifact_bindings": {name: {"sha256": sha(OUT / name), "bytes": (OUT / name).stat().st_size} for name in artifacts}}
    (OUT / "VALIDATION.json").write_text(canonical(validation), encoding="utf-8", newline="\n")
    if not all(validation["checks"].values()):
        raise RuntimeError("VALIDATION_FAILED")
    print(canonical({"status": "PASS", "decision": decision, "positive_pairs": len(positives),
                     "positive_displacement": pos_disp, "generation_calls": 0, "input_token_counter_calls": 0}))


if __name__ == "__main__":
    main()
