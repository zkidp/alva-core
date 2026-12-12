"""Thin prospective CL-MECH-05 derivative of the frozen CL-MECH-02 runner."""
import os
from pathlib import Path


HERE = Path(__file__).resolve().parent
BASE = HERE.parent / "cl-mech-02-immediate-post-edit-check" / "run_slot.py"
source = BASE.read_text(encoding="utf-8")
source = source.replace("HERE = Path(__file__).resolve().parent", "HERE = Path(os.environ['CLMECH05_HERE']).resolve()", 1)
source = source.replace('POST_EDIT = load("clmech02_post_edit_check", HERE / "post_edit_check.py")',
                        'POST_EDIT = load("clmech02_post_edit_check", HERE.parent / "cl-mech-02-immediate-post-edit-check" / "post_edit_check.py")', 1)
source = source.replace(
    'ADAPTER = load("clpilot_adapter", HERE.parent / "wf-02-tool-result-delivery-repair" / "workflow.py")',
    'ADAPTER = load("clpilot_adapter", HERE.parent / "wf-02-tool-result-delivery-repair" / "workflow.py")\nNAV = load("clmech05_navigator", HERE / "navigator.py")', 1)

old_request = '''def request_body(config, history):
    return {"model": config["model"], "reasoning": {"effort": config["reasoning"]},
            "input": history, "tools": WB.tools(), "parallel_tool_calls": False,
            "store": False, "stream": False, "background": False,
            "truncation": "disabled", "include": ["reasoning.encrypted_content"],
            "max_output_tokens": config["limits"]["max_output_tokens"]}
'''
new_request = '''def request_body(config, history, tools):
    return {"model": config["model"], "reasoning": {"effort": config["reasoning"]},
            "input": history, "tools": tools, "parallel_tool_calls": False,
            "store": False, "stream": False, "background": False,
            "truncation": "disabled", "include": ["reasoning.encrypted_content"],
            "max_output_tokens": config["limits"]["max_output_tokens"]}


def treatment_tools(condition):
    tools = WB.tools()
    if condition == "C0":
        return tools
    navigate = {"type": "function", "name": "navigate",
        "description": "Bounded, revision-bound structural navigation. Source remains authoritative; no function body is returned.",
        "parameters": {"type": "object", "properties": {
            "revision": {"type": "string", "description": "current source revision"},
            "view": {"type": "string", "enum": ["resolve", "module", "function"]},
            "name": {"type": "string"}},
            "required": ["revision", "view", "name"], "additionalProperties": False}, "strict": False}
    return tools[:-1] + [navigate, tools[-1]]


def treatment_system(condition):
    base = (SOURCE / "SYSTEM-PROMPT.txt").read_text(encoding="utf-8")
    if condition == "C0":
        return base
    return base + "\\n\\nTINY NAVIGATION SEED\\n" + (HERE / "NAVIGATION-SEED.txt").read_text(encoding="utf-8")
'''
if old_request not in source:
    raise RuntimeError("REQUEST_PATCH_POINT_MISSING")
source = source.replace(old_request, new_request, 1)

old_relevant = '''    relevant = {path: set(lines) for path, lines in slices["tasks"][slot["task"]][slot["language"]]["line_ranges"].items()}
    history = [
        {"role": "system", "content": (SOURCE / "SYSTEM-PROMPT.txt").read_text(encoding="utf-8")},'''
new_relevant = '''    relevant = {path: set(lines) for path, lines in slices["tasks"][slot["task"]][slot["language"]]["line_ranges"].items()}
    tool_surface = treatment_tools(slot["condition"])
    history = [
        {"role": "system", "content": treatment_system(slot["condition"])},'''
if old_relevant not in source:
    raise RuntimeError("HISTORY_PATCH_POINT_MISSING")
source = source.replace(old_relevant, new_relevant, 1)

source = source.replace('"automatic_post_edit_check_diagnostic_bytes": 0}',
'''"automatic_post_edit_check_diagnostic_bytes": 0,
               "navigate_calls": 0, "successful_navigate_calls": 0, "rejected_navigate_calls": 0,
               "navigate_view_types": {"resolve": 0, "module": 0, "function": 0},
               "navigation_response_utf8_bytes": 0, "navigation_response_provider_counted_tokens": 0}''', 1)
source = source.replace('"tools": WB.tools(), "analysis_slice_model_visible": False})',
'''"tools": tool_surface, "analysis_slice_model_visible": False,
        "navigation_seed_delivered": slot["condition"] == "C1",
        "navigation_seed_sha256": hashlib.sha256((HERE / "NAVIGATION-SEED.txt").read_bytes()).hexdigest() if slot["condition"] == "C1" else None})''', 1)
source = source.replace('body = request_body(config, history)', 'body = request_body(config, history, tool_surface)', 1)
source = source.replace('schemas = {tool["name"]: tool["parameters"] for tool in WB.tools()}',
                        'schemas = {tool["name"]: tool["parameters"] for tool in tool_surface}', 1)
source = source.replace('slot["condition"], ADAPTER,', '"C1", ADAPTER,', 1)

old_counter = '''    counter = BUDGET.InputTokenCounter(config["input_token_counter"]["endpoint"],
        config["input_token_counter"]["estimate_bytes_per_token"], config["input_token_counter"]["timeout_seconds"])
    seen, records, automatic_checks = set(), [], []'''
new_counter = '''    counter = BUDGET.InputTokenCounter(config["input_token_counter"]["endpoint"],
        config["input_token_counter"]["estimate_bytes_per_token"], config["input_token_counter"]["timeout_seconds"])
    navigator = NAV.Navigator(host, project, binary, counter, match.group(), config["model"])
    seen, records, automatic_checks = set(), [], []'''
if old_counter not in source:
    raise RuntimeError("COUNTER_PATCH_POINT_MISSING")
source = source.replace(old_counter, new_counter, 1)

old_counts = '''            elif name == "test": metrics["tests"] += 1
            elif name == "edit": metrics["edit_attempts"] += 1
            answer, terminal, automatic = POST_EDIT.execute(name, arguments, host,
                {"edits": metrics["accepted_edits"]}, "C1", ADAPTER,
                config["limits"]["max_post_edit_check_delivery_utf8_bytes"])'''
new_counts = '''            elif name == "test": metrics["tests"] += 1
            elif name == "edit": metrics["edit_attempts"] += 1
            elif name == "navigate":
                metrics["navigate_calls"] += 1
                metrics["navigate_view_types"][arguments["view"]] += 1
            if name == "navigate":
                answer, automatic = navigator.handle(arguments), None
                error = answer.get("result", {}).get("error") if isinstance(answer, dict) else None
                terminal = "CONFLICT_ACTION_TAIL_STOP" if error in ADAPTER.CONFLICT_ERRORS else None
                metrics["input_token_counter_external_calls"] = counter.external_calls
                if answer.get("ok") is True:
                    metrics["successful_navigate_calls"] += 1
                    nav_accounting = answer.get("accounting", {})
                    metrics["navigation_response_utf8_bytes"] += nav_accounting.get("navigation_response_utf8_bytes", 0)
                    metrics["navigation_response_provider_counted_tokens"] += nav_accounting.get("navigation_response_provider_counted_tokens", 0)
                else:
                    metrics["rejected_navigate_calls"] += 1
            else:
                answer, terminal, automatic = POST_EDIT.execute(name, arguments, host,
                    {"edits": metrics["accepted_edits"]}, "C1", ADAPTER,
                    config["limits"]["max_post_edit_check_delivery_utf8_bytes"])'''
if old_counts not in source:
    raise RuntimeError("DISPATCH_PATCH_POINT_MISSING")
source = source.replace(old_counts, new_counts, 1)

source = source.replace('values = {"successful_reads": 0, "unique_source_bytes": 0,',
                        'files_seen = set()\n    values = {"successful_reads": 0, "unique_source_bytes": 0,', 1)
source = source.replace('        values["successful_reads"] += 1\n        args = json.loads',
                        '        values["successful_reads"] += 1\n        args = json.loads', 1)
source = source.replace('        if path not in source_paths:\n            values["non_source_read_bytes"]',
                        '        if path not in source_paths:\n            values["non_source_read_bytes"]', 1)
source = source.replace('            continue\n        start = result["actual_range"]["start_line"]',
                        '            continue\n        files_seen.add(path)\n        start = result["actual_range"]["start_line"]', 1)
source = source.replace('    values["unique_source_lines"] = len(seen)',
                        '    values["distinct_source_files_visited"] = len(files_seen)\n    values["unique_source_lines"] = len(seen)', 1)
source = source.replace('first_edit["pre_edit_unique_source_bytes"] = pre_reads["unique_source_bytes"]',
'''first_edit["pre_edit_raw_source_bytes"] = pre_reads["relevant_delivered_bytes"] + pre_reads["other_source_delivered_bytes"]
        first_edit["pre_edit_source_files_visited"] = pre_reads["distinct_source_files_visited"]
        first_edit["pre_edit_unique_source_bytes"] = pre_reads["unique_source_bytes"]''', 1)
source = source.replace('"automatic_retries": 0, "replacement_runs": 0}',
'''"navigation_seed_delivered": slot["condition"] == "C1",
        "navigation_consumed": metrics["successful_navigate_calls"] > 0,
        "automatic_retries": 0, "replacement_runs": 0}''', 1)

namespace = {"__name__": "clmech05_derived_runner", "__file__": str(BASE)}
previous = os.environ.get("CLMECH05_HERE")
os.environ["CLMECH05_HERE"] = str(HERE)
try:
    exec(compile(source, str(BASE), "exec"), namespace)
    DERIVED = namespace
    if __name__ == "__main__":
        namespace["main"]()
finally:
    if previous is None:
        os.environ.pop("CLMECH05_HERE", None)
    else:
        os.environ["CLMECH05_HERE"] = previous
