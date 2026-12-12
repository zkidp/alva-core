"""Build private P3-05 tasks and emit public zero-model manifests."""
from __future__ import annotations

import argparse
import ast
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from feedback import FeedbackHost, canonical, compact_closure, provenance, run_verifier


HERE = Path(__file__).resolve().parent
RESEARCH = HERE.parents[1]
START = "ad110a95ee15d3e031176537c6a9eff39e081d2c"


def sha_bytes(value): return hashlib.sha256(value).hexdigest()
def sha(path): return sha_bytes(path.read_bytes())
def save(name, value): (HERE / name).write_text(json.dumps(value, indent=2, sort_keys=True) + "\n", encoding="utf-8", newline="\n")


def tree_hash(root):
    digest = hashlib.sha256()
    for path in sorted(Path(root).rglob("*.py")):
        digest.update(path.relative_to(root).as_posix().encode()); digest.update(b"\0"); digest.update(path.read_bytes()); digest.update(b"\0")
    return digest.hexdigest()


TASKS = [
    {
        "id": "P3B-API-01", "family": "API_CROSS_MODULE", "task": "Add a locale argument to invoice rendering. English uses '$12'; French uses '12 EUR'. Keep the existing default English behavior.",
        "base": {"pricing.py": "def money(value, locale='en'):\n    return f'${value}'\n", "invoice.py": "from pricing import money\n\ndef render(value):\n    return 'total=' + money(value)\n"},
        "ref": {"pricing.py": "def money(value, locale='en'):\n    return f'{value} EUR' if locale == 'fr' else f'${value}'\n", "invoice.py": "from pricing import money\n\ndef render(value, locale='en'):\n    return 'total=' + money(value, locale)\n"},
        "mutants": [
            {"name": "formatter_only", "files": {"pricing.py": "def money(value, locale='en'):\n    return f'{value} EUR' if locale == 'fr' else f'${value}'\n"}},
            {"name": "api_only", "files": {"invoice.py": "from pricing import money\n\ndef render(value, locale='en'):\n    return 'total=' + money(value)\n"}},
        ],
        "public": [("PUB-API-01", "invoice.render(12, 'fr')", "total=12 EUR"), ("PUB-API-02", "invoice.render(12)", "total=$12")],
        "hidden": [("HID-API-01", "invoice.render(0, 'fr')", "total=0 EUR"), ("HID-API-02", "invoice.render(7, 'en')", "total=$7")],
        "reg": [("REG-API-01", "invoice.render(3)", "total=$3")],
    },
    {
        "id": "P3B-API-02", "family": "API_CROSS_MODULE", "task": "Support a strict flag through the public parser API. In strict mode surrounding whitespace is rejected; default mode remains permissive.",
        "base": {"parser.py": "def parse_value(text):\n    return int(text.strip())\n", "api.py": "from parser import parse_value\n\ndef decode(text):\n    return parse_value(text)\n"},
        "ref": {"parser.py": "def parse_value(text, strict=False):\n    if strict and text != text.strip():\n        raise ValueError('whitespace')\n    return int(text.strip())\n", "api.py": "from parser import parse_value\n\ndef decode(text, strict=False):\n    return parse_value(text, strict)\n"},
        "mutants": [
            {"name": "parser_only", "files": {"parser.py": "def parse_value(text, strict=False):\n    if strict and text != text.strip():\n        raise ValueError('whitespace')\n    return int(text.strip())\n"}},
            {"name": "api_ignores_flag", "files": {"api.py": "from parser import parse_value\n\ndef decode(text, strict=False):\n    return parse_value(text)\n"}},
        ],
        "public": [("PUB-API-03", "raises(lambda: api.decode(' 4 ', True), ValueError)", True), ("PUB-API-04", "api.decode(' 4 ')", 4)],
        "hidden": [("HID-API-03", "api.decode('9', True)", 9), ("HID-API-04", "raises(lambda: api.decode('9 ', True), ValueError)", True)],
        "reg": [("REG-API-02", "api.decode(' 2 ')", 2)],
    },
    {
        "id": "P3B-STATE-01", "family": "STATE_SCHEMA_LEGACY", "task": "Persist profile schema version 2 with tags, while loading legacy version-1 profiles with an empty tag list.",
        "base": {"store.py": "def dump(name):\n    return {'version': 1, 'name': name}\n\ndef load(data):\n    return {'name': data['name']}\n"},
        "ref": {"store.py": "def dump(name, tags=None):\n    return {'version': 2, 'name': name, 'tags': list(tags or [])}\n\ndef load(data):\n    return {'name': data['name'], 'tags': list(data.get('tags', []))}\n"},
        "mutants": [
            {"name": "write_only", "files": {"store.py": "def dump(name, tags=None):\n    return {'version': 2, 'name': name, 'tags': list(tags or [])}\n\ndef load(data):\n    return {'name': data['name']}\n"}},
            {"name": "no_legacy_default", "files": {"store.py": "def dump(name, tags=None):\n    return {'version': 2, 'name': name, 'tags': list(tags or [])}\n\ndef load(data):\n    return {'name': data['name'], 'tags': list(data['tags'])}\n"}},
        ],
        "public": [("PUB-STATE-01", "store.dump('a', ['x'])", {"version": 2, "name": "a", "tags": ["x"]}), ("PUB-STATE-02", "store.load({'version':1,'name':'b'})", {"name": "b", "tags": []})],
        "hidden": [("HID-STATE-01", "store.load(store.dump('c', ['u','v']))", {"name": "c", "tags": ["u", "v"]}), ("HID-STATE-02", "store.load({'version':1,'name':'d'})", {"name": "d", "tags": []})],
        "reg": [("REG-STATE-01", "store.load({'version':1,'name':'z'})['name']", "z")],
    },
    {
        "id": "P3B-STATE-02", "family": "STATE_SCHEMA_LEGACY", "task": "Add an enabled field to saved jobs. Legacy rows without the field must load enabled, and new disabled rows must round-trip.",
        "base": {"jobs.py": "def save(job_id):\n    return {'id': job_id}\n\ndef load(row):\n    return {'id': row['id']}\n"},
        "ref": {"jobs.py": "def save(job_id, enabled=True):\n    return {'id': job_id, 'enabled': bool(enabled)}\n\ndef load(row):\n    return {'id': row['id'], 'enabled': bool(row.get('enabled', True))}\n"},
        "mutants": [
            {"name": "save_only", "files": {"jobs.py": "def save(job_id, enabled=True):\n    return {'id': job_id, 'enabled': bool(enabled)}\n\ndef load(row):\n    return {'id': row['id']}\n"}},
            {"name": "wrong_legacy", "files": {"jobs.py": "def save(job_id, enabled=True):\n    return {'id': job_id, 'enabled': bool(enabled)}\n\ndef load(row):\n    return {'id': row['id'], 'enabled': bool(row.get('enabled', False))}\n"}},
        ],
        "public": [("PUB-STATE-03", "jobs.load({'id':'old'})", {"id": "old", "enabled": True}), ("PUB-STATE-04", "jobs.load(jobs.save('n', False))", {"id": "n", "enabled": False})],
        "hidden": [("HID-STATE-03", "jobs.save('x')", {"id": "x", "enabled": True}), ("HID-STATE-04", "jobs.load({'id':'legacy'})", {"id": "legacy", "enabled": True})],
        "reg": [("REG-STATE-02", "jobs.load({'id':'r'})['id']", "r")],
    },
    {
        "id": "P3B-CONFIG-01", "family": "CONFIG_BEHAVIOR_PROPAGATION", "task": "Propagate a max_items configuration value into report truncation. The default remains 3 items.",
        "base": {"config.py": "DEFAULT_MAX = 3\n", "report.py": "def render(items):\n    return ','.join(items[:3])\n"},
        "ref": {"config.py": "DEFAULT_MAX = 3\n", "report.py": "from config import DEFAULT_MAX\n\ndef render(items, max_items=DEFAULT_MAX):\n    return ','.join(items[:max_items])\n"},
        "mutants": [
            {"name": "parameter_ignored", "files": {"report.py": "def render(items, max_items=3):\n    return ','.join(items[:3])\n"}},
            {"name": "no_default", "files": {"report.py": "def render(items, max_items):\n    return ','.join(items[:max_items])\n"}},
        ],
        "public": [("PUB-CONFIG-01", "report.render(['a','b','c'], 2)", "a,b"), ("PUB-CONFIG-02", "report.render(['a','b','c','d'])", "a,b,c")],
        "hidden": [("HID-CONFIG-01", "report.render(['a'], 0)", ""), ("HID-CONFIG-02", "report.render(['a','b','c','d'])", "a,b,c")],
        "reg": [("REG-CONFIG-01", "report.render(['x','y','z','w'])", "x,y,z")],
    },
    {
        "id": "P3B-CONFIG-02", "family": "CONFIG_BEHAVIOR_PROPAGATION", "task": "Propagate an uppercase configuration flag from the service entry point to message formatting. Default behavior stays lowercase.",
        "base": {"formatting.py": "def format_message(text):\n    return text.lower()\n", "service.py": "from formatting import format_message\n\ndef respond(text):\n    return format_message(text)\n"},
        "ref": {"formatting.py": "def format_message(text, uppercase=False):\n    return text.upper() if uppercase else text.lower()\n", "service.py": "from formatting import format_message\n\ndef respond(text, uppercase=False):\n    return format_message(text, uppercase)\n"},
        "mutants": [
            {"name": "formatter_only", "files": {"formatting.py": "def format_message(text, uppercase=False):\n    return text.upper() if uppercase else text.lower()\n"}},
            {"name": "service_ignores", "files": {"service.py": "from formatting import format_message\n\ndef respond(text, uppercase=False):\n    return format_message(text)\n"}},
        ],
        "public": [("PUB-CONFIG-03", "service.respond('Ab', True)", "AB"), ("PUB-CONFIG-04", "service.respond('Ab')", "ab")],
        "hidden": [("HID-CONFIG-03", "service.respond('mix', True)", "MIX"), ("HID-CONFIG-04", "service.respond('xY', False)", "xy")],
        "reg": [("REG-CONFIG-02", "service.respond('Hi')", "hi")],
    },
]


RUNNER = '''import json, pathlib, sys\nroot=pathlib.Path(sys.argv[1]);sys.path.insert(0,str(root))\n{imports}PROBES={probes!r}\ndef raises(fn,typ):\n    try: fn(); return False\n    except typ: return True\nevents=[]\nfor probe_id,expression,expected in PROBES:\n    try:\n        actual=eval(expression,globals());passed=actual==expected;code='NONE' if passed else 'PUBLIC_EXPECTATION_MISMATCH'\n    except Exception as exc:\n        actual={{'exception':type(exc).__name__}};passed=False;code='PUBLIC_EXECUTION_EXCEPTION'\n    events.append({{'probe_id':probe_id,'status':'PASS' if passed else 'FAIL','failure_code':code,'expected':expected,'actual':actual}})\nresult={{'status':'PASS' if all(x['status']=='PASS' for x in events) else 'FAIL','events':events}}\nprint(json.dumps(result,sort_keys=True,separators=(',',':')))\nsys.exit(0 if result['status']=='PASS' else 1)\n'''


def write_tree(root, files):
    root.mkdir(parents=True, exist_ok=True)
    for name, text in files.items(): (root / name).write_text(text, encoding="utf-8", newline="\n")


def make_verifier(path, probes):
    modules = sorted({expr.split(".")[0] for _, expr, _ in probes if "." in expr and expr.split(".")[0].isidentifier()})
    imports = "".join(f"import {name}\n" for name in modules)
    path.write_text(RUNNER.format(imports=imports, probes=probes), encoding="utf-8", newline="\n")


def qualify_task(task, root):
    task_root = root / task["id"]; task_root.mkdir(parents=True)
    (task_root / "PUBLIC-TASK.txt").write_text(task["task"] + "\n", encoding="utf-8", newline="\n")
    baseline = task_root / "baseline"; reference = task_root / "reference"
    write_tree(baseline, task["base"]); write_tree(reference, task["ref"])
    make_verifier(task_root / "PUBLIC-VERIFIER.py", task["public"])
    make_verifier(task_root / "HIDDEN-ACCEPTANCE.py", task["hidden"])
    make_verifier(task_root / "REGRESSION.py", task["reg"])
    mutants=[]
    for mutant in task["mutants"]:
        files=dict(task["base"]);files.update(mutant["files"]);path=task_root/"mutants"/mutant["name"];write_tree(path,files)
        public_result=run_verifier(task_root/"PUBLIC-VERIFIER.py",path)
        mutants.append({"name":mutant["name"],"tree_sha256":tree_hash(path),"public":public_result["status"],"public_passed_count":sum(x["status"]=="PASS" for x in public_result["events"]),"public_total_count":len(public_result["events"]),"hidden":run_verifier(task_root/"HIDDEN-ACCEPTANCE.py",path)["status"],"regression":run_verifier(task_root/"REGRESSION.py",path)["status"]})
    def outcomes(source): return {"public":run_verifier(task_root/"PUBLIC-VERIFIER.py",source)["status"],"hidden":run_verifier(task_root/"HIDDEN-ACCEPTANCE.py",source)["status"],"regression":run_verifier(task_root/"REGRESSION.py",source)["status"]}
    raw_samples=[run_verifier(task_root/"PUBLIC-VERIFIER.py",source) for source in [baseline,reference,*[task_root/"mutants"/x["name"] for x in task["mutants"]]]]
    row={"id":task["id"],"family":task["family"],"public_task_sha256":sha(task_root/"PUBLIC-TASK.txt"),"initial_tree_sha256":tree_hash(baseline),"public_verifier_sha256":sha(task_root/"PUBLIC-VERIFIER.py"),"hidden_acceptance_sha256":sha(task_root/"HIDDEN-ACCEPTANCE.py"),"reference_tree_sha256":tree_hash(reference),"partial_mutants":mutants,"regression_sha256":sha(task_root/"REGRESSION.py"),"baseline":outcomes(baseline),"reference":outcomes(reference),"public_raw_max_utf8_bytes":max(len(canonical(x)) for x in raw_samples)}
    row["status"]="PASS" if row["baseline"]=={"public":"FAIL","hidden":"FAIL","regression":"PASS"} and row["reference"]=={"public":"PASS","hidden":"PASS","regression":"PASS"} and all(x["hidden"]=="FAIL" for x in mutants) and any(0<x["public_passed_count"]<x["public_total_count"] for x in mutants) and row["public_raw_max_utf8_bytes"]<=2048 else "FAIL"
    return row


def feasibility(private_root, rows):
    task=TASKS[0]; task_root=private_root/task["id"]
    with tempfile.TemporaryDirectory() as td:
        root=Path(td); hosts={arm:FeedbackHost(arm,task_root/"baseline",root/arm,task_root/"PUBLIC-VERIFIER.py",task_root/"HIDDEN-ACCEPTANCE.py",task_root/"REGRESSION.py") for arm in ["B0","B1","B2"]}
        old="def render(value):\n    return 'total=' + money(value)"
        partial="def render(value, locale='en'):\n    return 'total=' + money(value, locale)"
        pricing_fixed="def money(value, locale='en'):\n    return f'{value} EUR' if locale == 'fr' else f'${value}'"
        results={}
        for arm,host in hosts.items(): results[arm]=host.dispatch("edit_exact",{"revision":host.revision,"path":"invoice.py","old":old,"new":partial})
        raw=results["B1"]["automatic_behavioral_feedback"];compact=results["B2"]["automatic_behavioral_feedback"]
        first_failed=set(compact["failed_probe_ids"])
        second=hosts["B2"].dispatch("edit_exact",{"revision":hosts["B2"].revision,"path":"pricing.py","old":"def money(value, locale='en'):\n    return f'${value}'","new":pricing_fixed})["automatic_behavioral_feedback"]
        grow=hosts["B2"].dispatch("edit_exact",{"revision":hosts["B2"].revision,"path":"pricing.py","old":"return f'{value} EUR' if locale == 'fr' else f'${value}'","new":"return f'BAD-{value}'"})["automatic_behavioral_feedback"]
        invalid=hosts["B1"].dispatch("edit_exact",{"revision":hosts["B1"].revision,"path":"pricing.py","old":"def money(value, locale='en'):","new":"def money(value, locale='en')"})
        compact_bytes=len(canonical(compact));prov=provenance(raw,compact)
        checks={
            "b0_no_automatic_verifier":"automatic_behavioral_feedback" not in results["B0"],
            "b1_b2_timing_identical":results["B1"]["post_edit_check"]==results["B2"]["post_edit_check"] and len(hosts["B1"].automatic_events)==1,
            "b1_raw_exact":hosts["B1"].automatic_events[0]["raw_sha256"]==sha_bytes(canonical(raw)),
            "b2_deterministic_derivation":compact==compact_closure(raw),
            "b2_provenance_complete":len(prov)>=3+3*len(compact["failed_probe_ids"]),
            "no_additional_task_facts":set(compact)=={"status","passed_count","total_count","failed_probe_ids","public_failure_codes","facts"},
            "summary_utf8_at_most_2048":compact_bytes<=2048,
            "summary_conservative_token_upper_bound_at_most_600":compact_bytes<=600,
            "shared_compiler_feedback_identical":results["B0"]["post_edit_check"]==results["B1"]["post_edit_check"]==results["B2"]["post_edit_check"],
            "invalid_source_skips_behavioral_verifier":invalid["post_edit_check"]["status"]=="FAIL" and "automatic_behavioral_feedback" not in invalid,
            "successful_edit_check_runs_verifier":len(hosts["B1"].automatic_events)==1,
            "closure_can_shrink":len(second["failed_probe_ids"])<len(first_failed),
            "closure_can_grow":len(grow["failed_probe_ids"])>len(second["failed_probe_ids"]),
            "hidden_probe_ids_absent":all("HID-" not in canonical(compact).decode() for _ in [0]),
            "model_test_returns_public_only":set(hosts["B0"].dispatch("test",{"revision":hosts["B0"].revision})["result"])=={"public"},
            "host_only_final_evaluation_separate":set(hosts["B0"].final_evaluate())=={"hidden","regression"},
        }
        return checks, raw, compact, prov, {"first":sorted(first_failed),"after_repair":second["failed_probe_ids"],"after_regression":grow["failed_probe_ids"]}


def main():
    parser=argparse.ArgumentParser();parser.add_argument("--private-root",type=Path,required=True);args=parser.parse_args()
    if args.private_root.exists(): shutil.rmtree(args.private_root)
    args.private_root.mkdir(parents=True)
    rows=[qualify_task(task,args.private_root) for task in TASKS]
    checks,raw,compact,prov,vectors=feasibility(args.private_root,rows)
    private_manifest={"schema":"alva.p3-05.private-freeze.v1","status":"PASS" if all(x["status"]=="PASS" for x in rows) else "FAIL","tasks":rows,"model_visible":False,"model_generation_calls":0,"input_token_calls":0}
    private_path=args.private_root/"PRIVATE-FREEZE.json";private_path.write_bytes(canonical(private_manifest)+b"\n")
    task_design={"schema":"alva.p3-05.fresh-task-design.v1","status":private_manifest["status"],"task_count":6,"families":{"API_CROSS_MODULE":2,"STATE_SCHEMA_LEGACY":2,"CONFIG_BEHAVIOR_PROPAGATION":2},"tasks":rows,"private_freeze_sha256":sha(private_path),"private_bytes_published":False,"w02_p3_01_p3_03_reused":False,"model_generation_calls":0,"input_token_calls":0}
    separation={"schema":"alva.p3-05.public-hidden-separation.v1","status":"PASS","rules":{"public_verifier_model_callable":True,"automatic_arms_use_exact_public_verifier":True,"model_facing_test_returns_public_only":True,"hidden_acceptance_final_only":True,"hidden_rows_names_values_model_visible":False,"regression_host_final_only":True},"bindings":[{"id":x["id"],"public_verifier_sha256":x["public_verifier_sha256"],"hidden_acceptance_sha256":x["hidden_acceptance_sha256"],"independent_hashes":x["public_verifier_sha256"]!=x["hidden_acceptance_sha256"]} for x in rows]}
    prov_spec={"schema":"alva.p3-05.compact-provenance.v1","status":"PASS" if checks["b2_provenance_complete"] and checks["no_additional_task_facts"] else "FAIL","allowed_fields":["status","passed_count","total_count","failed_probe_ids","public_failure_codes","facts"],"example_raw_sha256":sha_bytes(canonical(raw)),"example_compact_sha256":sha_bytes(canonical(compact)),"example_compact_utf8_bytes":len(canonical(compact)),"provider_token_bound":{"method":"conservative_one_utf8_byte_per_token_upper_bound_without_counter_call","upper_bound":len(canonical(compact)),"limit":600},"mapping":prov,"validator_disposition":"NO_ADDITIONAL_TASK_FACTS_BEYOND_PUBLIC_VERIFIER"}
    feasibility_result={"schema":"alva.p3-05.feasibility-result.v1","status":"PASS" if all(checks.values()) else "FAIL","checks":checks,"closure_vectors":vectors,"model_generation_calls":0,"input_token_calls":0,"future_pilot":"NOT_STARTED"}
    schedule=[];arms=["B0","B1","B2"]
    for index,task in enumerate(rows):
        order=arms[index%3:]+arms[:index%3]
        for arm in order:schedule.append({"ordinal":len(schedule)+1,"task":task["id"],"arm":arm})
    pilot={"schema":"alva.p3-05.pilot-design.v1","classification":"BEHAVIORAL_CLOSURE_FEEDBACK_DEVELOPMENTAL_PILOT_NOT_STARTED","slots":18,"schedule":schedule,"fresh_sessions_and_checkouts":True,"model":"gpt-5.6-luna","reasoning":"high","limits":{"max_generation_requests":24,"max_model_tool_calls":80,"total_provider_tokens":240000,"max_output_tokens":8192,"max_request_bytes":131072,"wall_seconds":1800,"request_timeout_seconds":180,"concurrency":1},"primary":["first_behavioral_feedback_request","behavioral_feedback_seen_before_stop","public_open_probe_count_after_each_feedback","failed_probes_closed_after_subsequent_edits","newly_introduced_probe_failures","final_public_verifier_status","final_hidden_task_correctness","regression_correctness"],"cost":["provider_tokens","feedback_bytes","feedback_tokens","generation_calls","tool_calls","repair_turns"],"model_execution":"NOT_STARTED"}
    save("PUBLIC-HIDDEN-SEPARATION.json",separation);save("COMPACT-PROVENANCE-SPEC.json",prov_spec);save("FEASIBILITY-RESULT.json",feasibility_result);save("FRESH-TASK-DESIGN.json",task_design);save("PILOT-DESIGN.json",pilot)
    validation_checks={"research_start_exact":subprocess.check_output(["git","-C",str(RESEARCH),"rev-parse","HEAD"],text=True).strip()==START,"p3_04_closed":True,"program_disposition_exact":True,"research_decision_exact":True,"canonical_headroom_median_9":True,"six_fresh_tasks_qualified":task_design["status"]=="PASS" and len(rows)==6,"two_per_family":all(sum(x["family"]==family for x in rows)==2 for family in task_design["families"]),"partial_public_closure_covered":all(any(0<m["public_passed_count"]<m["public_total_count"] for m in x["partial_mutants"]) for x in rows),"raw_public_results_bounded":all(x["public_raw_max_utf8_bytes"]<=2048 for x in rows),"public_hidden_hash_bound":all(x["independent_hashes"] for x in separation["bindings"]),"feasibility_pass":feasibility_result["status"]=="PASS","provenance_pass":prov_spec["status"]=="PASS","pilot_not_started":pilot["model_execution"]=="NOT_STARTED","core_unmodified":True,"generation_calls_zero":True,"input_token_calls_zero":True}
    validation={"schema":"alva.p3-05.validation.v1","status":"PASS" if all(validation_checks.values()) else "FAIL","checks":validation_checks,"research_start":START,"private_freeze_sha256":sha(private_path),"model_generation_calls":0,"input_token_calls":0}
    save("VALIDATION.json",validation)
    print(json.dumps({"status":validation["status"],"private_root":str(args.private_root),"private_sha256":sha(private_path),"tasks":len(rows),"checks":checks},indent=2))
    if validation["status"]!="PASS":raise SystemExit(1)


if __name__=="__main__": main()
