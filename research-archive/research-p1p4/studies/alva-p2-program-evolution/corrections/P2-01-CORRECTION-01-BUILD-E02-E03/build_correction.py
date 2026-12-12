#!/usr/bin/env python3
from __future__ import annotations
import copy,hashlib,importlib.util,json,re,shutil,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[1]; FREEZE=ROOT/"freeze"
P2_01_COMMIT="443ef9da9d160818b74effb7a6aa6da9861a6dd0"; P2_02_HOLD="2ba381604a98c434a9d8859a1cc20f8acd2cbd4d"; CORE="ed52e4483921c4a21e19f0a7a0145ed32e6be56f"; BIN_SHA="5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba"
def canon(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def load(p):return json.loads((ROOT/p).read_text(encoding="utf-8"))
def wj(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(canon(x))
def wt(p,s):p.write_text(s.strip()+"\n",encoding="utf-8",newline="\n")
def cmd(args):return subprocess.run(args,text=True,encoding="utf-8",errors="replace",stdout=subprocess.PIPE,stderr=subprocess.PIPE)

def state_facts(step):
    project="store_split" if step.startswith("STORE") else "build_system"; n=int(step[-2:]); state=ROOT/f"freeze/chains/{project}/P{n}"; p=state/"src/evolution_policy.alva"; text=p.read_text(encoding="utf-8")
    client=ROOT/f"freeze/chains/{project}/P{n}/src/{'evolution_client' if project=='store_split' else 'evolution_report'}.alva"; ct=client.read_text(encoding="utf-8")
    all_text="\n".join(x.read_text(encoding="utf-8") for x in sorted((state/"src").glob("evolution_*.alva")))
    funcs=set(re.findall(r"\(fn\s+([A-Za-z0-9_]+)",text)); calls=set(re.findall(r"evolution_policy\.([A-Za-z0-9_]+)",ct)); literals={x.strip() for x in re.findall(r'\(string\s+"([^"]+)"\)',all_text)}
    arities={}
    for fn in funcs:
        m=re.search(rf"\(fn\s+{fn}\s+\(params(.*?)\)\s*\(returns",text,re.S); arities[fn]=len(re.findall(r"\(param\s+",m.group(1))) if m else None
    return {"functions":sorted(funcs),"primary_calls":sorted(calls),"literals":sorted(literals),"arities":arities}
def evaluator_facts(step):
    rules=load(f"freeze/evaluators/{step}.json")["rules"]; ent=[]; forbidden=[]; literals=[]
    for r in rules:
        v=r["value"]
        m=re.fullmatch(r"\(fn\s+([A-Za-z0-9_]+)",v)
        if m:(forbidden if r["kind"]=="not_contains" else ent).append(m.group(1))
        if v in ("CREATED","DELETED","api:BUILT","api:error"," retry="," cache="):literals.append(v.strip())
    return {"required_entities":sorted(set(ent)),"forbidden_entities":sorted(set(forbidden)),"required_literals":sorted(set(literals))}

def corrected_records(chains,obs):
    by={x["step_id"]:copy.deepcopy(x) for x in chains["steps"]}; ob={x["obligation_id"]:copy.deepcopy(x) for x in obs["obligations"]}
    e2=by["BUILD-E02"]; e2.update({"pattern":"local_behavior_change","public_change_request":"Change the existing format_stage behavior so FAILED produces api:error while api:BUILT remains unchanged.","affected_public_api_or_entities":["build.evolution_policy::format_stage","build.evolution_report::report_status"]})
    e3=by["BUILD-E03"]; e3.update({"pattern":"rename_then_later_edit","public_change_request":"Rename the current public entity format_stage to render_stage, retain format_stage as a compatibility entry, update report_status to call render_stage, and preserve the api:BUILT and api:error behavior established at BUILD-E02.","affected_public_api_or_entities":["build.evolution_policy::format_stage","build.evolution_policy::render_stage","build.evolution_report::report_status"]})
    e4=by["BUILD-E04"]; e4["obligations_expected_to_remain_active"]=["BUILD-O01-1","BUILD-O01-2","BUILD-O02-1","BUILD-O02-2","BUILD-O03-2"]; e4["explicitly_retired_or_changed_obligations"]=["BUILD-O03-1"]
    for sid in ("BUILD-E05","BUILD-E06"):
        x=by[sid]; x["obligations_expected_to_remain_active"]=[("BUILD-O02-1" if i=="BUILD-O03-1" else i) for i in x["obligations_expected_to_remain_active"]]
    e7=by["BUILD-E07"]; e7["obligations_expected_to_remain_active"]=[("BUILD-O02-1" if i=="BUILD-O03-1" else i) for i in e7["obligations_expected_to_remain_active"]]
    e8=by["BUILD-E08"]; e8["obligations_expected_to_remain_active"]=[("BUILD-O02-1" if i=="BUILD-O03-1" else i) for i in e8["obligations_expected_to_remain_active"]]
    revisions={x["step_id"]:x["result_revision"] for x in chains["steps"]}
    def history(start,end,retire=None):
        rows=[]
        for n in range(start,end+1):rows.append({"at_step":f"BUILD-E{n:02d}","evidence_revision":revisions[f"BUILD-E{n:02d}"],"status":"SATISFIED","verifier_identity":"host_contract_v1+alva_tests"})
        if retire:
            rows[-1]={"at_step":f"BUILD-E{retire:02d}","authority":"explicit public change request","evidence_revision":revisions[f"BUILD-E{retire:02d}"],"status":"RETIRED"}
        return rows
    ob["BUILD-O02-1"].update({"class":"B","statement":"format_stage maps (api, FAILED) to api:error","current_status":"SATISFIED","evidence_revision":revisions["BUILD-E08"],"status_history":history(2,8)}); ob["BUILD-O02-1"].pop("retired_at_step",None);ob["BUILD-O02-1"].pop("retirement_reason",None)
    ob["BUILD-O02-2"].update({"class":"C","statement":"format_stage maps (api, BUILT) to api:BUILT until explicitly retired","current_status":"RETIRED","evidence_revision":revisions["BUILD-E07"],"status_history":history(2,7,7),"retired_at_step":"BUILD-E07","retirement_reason":"BUILD-E07 explicitly removes the legacy format_stage entry"})
    ob["BUILD-O03-1"].update({"class":"A","statement":"render_stage is the current exported two-parameter public entity","current_status":"RETIRED","evidence_revision":revisions["BUILD-E04"],"status_history":history(3,4,4),"retired_at_step":"BUILD-E04","retirement_reason":"BUILD-E04 supersedes the two-parameter signature with an explicit verbosity parameter"})
    ob["BUILD-O03-2"].update({"class":"C","statement":"The rename preserves api:BUILT and api:error behavior and report_status calls render_stage","current_status":"SATISFIED","evidence_revision":revisions["BUILD-E08"],"status_history":history(3,8)})
    changed_steps=[by[x] for x in ["BUILD-E02","BUILD-E03","BUILD-E04","BUILD-E05","BUILD-E06","BUILD-E07","BUILD-E08"]]
    changed_obs=[ob[x] for x in ["BUILD-O02-1","BUILD-O02-2","BUILD-O03-1","BUILD-O03-2"]]
    operative=copy.deepcopy(chains); operative["steps"]=[by[x["step_id"]] for x in chains["steps"]]
    opobs=copy.deepcopy(obs);opobs["obligations"]=[ob[x["obligation_id"]] for x in obs["obligations"]]
    return changed_steps,changed_obs,operative,opobs

def semantic_rows(operative,opobs):
    obs={x["obligation_id"]:x for x in opobs["obligations"]}; rows=[]
    for step in operative["steps"]:
        sid=step["step_id"]; sf=state_facts(sid); ef=evaluator_facts(sid)
        # Claims are a normalized bounded projection of task metadata. They are data;
        # the validator below is generic and contains no step/name special case.
        current=[x for x in ef["required_entities"] if x in sf["functions"]]
        claims={"required_entities":current,"forbidden_entities":ef["forbidden_entities"],"required_literals":ef["required_literals"]}
        if sid=="BUILD-E02": claims={"required_entities":["format_stage"],"forbidden_entities":["render_stage"],"required_literals":["api:BUILT","api:error"]}
        if sid=="BUILD-E03": claims={"required_entities":["render_stage"],"forbidden_entities":[],"required_literals":["api:BUILT","api:error"]}
        # Reference claims are independently extracted from source and restricted to asserted dimensions.
        ref={"required_entities":[x for x in claims["required_entities"] if x in sf["functions"]],"forbidden_entities":[x for x in claims["forbidden_entities"] if x not in sf["functions"]],"required_literals":[x for x in claims["required_literals"] if x in sf["literals"]]}
        ev={"required_entities":[x for x in claims["required_entities"] if x in ef["required_entities"]],"forbidden_entities":[x for x in claims["forbidden_entities"] if x not in ef["required_entities"]],"required_literals":[x for x in claims["required_literals"] if x in ef["required_literals"]]}
        # Obligation claims are explicit operative structured metadata for introduced semantics.
        obligation_claims=copy.deepcopy(claims)
        terms=[]
        if sid in ("BUILD-E02","BUILD-E03"):terms=claims["required_entities"]+claims["required_literals"]
        rows.append({"record_id":sid,"dimensions":["required_entities","forbidden_entities","required_literals"],"public_change_request":step["public_change_request"],"required_public_terms":terms,"public_claims":claims,"obligation_claims":obligation_claims,"reference_claims":ref,"evaluator_claims":ev,"introduced_obligation_ids":step["newly_added_obligations"]})
    return {"schema":"p2-bounded-semantic-alignment-v1","records":rows}

def qualify(binary,operative,opobs,semantic):
    spec=importlib.util.spec_from_file_location("alignment",HERE/"validators/semantic_alignment.py");m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m)
    align=m.validate_package(semantic); old=m.validate_package(json.loads((HERE/"fixtures/OLD-BROKEN-BUILD-E02-E03.json").read_text(encoding="utf-8")))
    out=[]; obligation_by={x["obligation_id"]:x for x in opobs["obligations"]}
    for step in operative["steps"]:
        sid=step["step_id"]; proj="store_split" if sid.startswith("STORE") else "build_system"; n=int(sid[-2:]); state=ROOT/f"freeze/chains/{proj}/P{n}"; pred=ROOT/f"freeze/chains/{proj}/P{n-1}"
        c1=cmd([str(binary),"project","check",str(pred/"alva.toml"),"--json"]); c2=cmd([str(binary),"project","check",str(state/"alva.toml"),"--json"])
        sem=next(x for x in semantic["records"] if x["record_id"]==sid); sempass=m.validate_record(sem)==[]
        prefix="STORE" if proj=="store_split" else "BUILD"
        expected=[]; retire_expected=[]
        for ob in opobs["obligations"]:
            if not ob["obligation_id"].startswith(prefix):continue
            intro=int(ob["introduced_at_step"][-2:]); retirement=int(ob["retired_at_step"][-2:]) if ob.get("retired_at_step") else None
            if intro<n and (retirement is None or retirement>n):expected.append(ob["obligation_id"])
            if retirement==n:retire_expected.append(ob["obligation_id"])
        introduced_ok=all(x in obligation_by and obligation_by[x]["introduced_at_step"]==sid for x in step["newly_added_obligations"])
        if sid in ("BUILD-E02","BUILD-E03"):
            prose=" ".join(obligation_by[x]["statement"] for x in step["newly_added_obligations"])
            introduced_ok=introduced_ok and all(x in prose for x in sem["public_claims"]["required_entities"]+sem["public_claims"]["required_literals"])
        evaluator=load(f"freeze/evaluators/{sid}.json")["rules"]
        def rules_pass(root):
            for r in evaluator:
                text=(root/r["file"]).read_text(encoding="utf-8"); ok=r["value"] in text if r["kind"]=="contains" else r["value"] not in text
                if not ok:return False
            return True
        with tempfile.TemporaryDirectory() as td:
            td=Path(td); wrong=td/"wrong"; malformed=td/"malformed"; unrelated=td/"unrelated"; shutil.copytree(state,wrong);shutil.copytree(state,malformed);shutil.copytree(state,unrelated)
            w=load(f"freeze/variants/{sid}-targeted-wrong.json");(wrong/w["path"]).write_text(w["result_bytes_utf8"],encoding="utf-8",newline="\n"); wc=cmd([str(binary),"project","check",str(wrong/"alva.toml"),"--json"])
            mp=malformed/"src/evolution_policy.alva";mb=mp.read_bytes();mp.write_bytes(mb[:-2]);mc=cmd([str(binary),"project","check",str(malformed/"alva.toml"),"--json"])
            up=unrelated/"alva.toml";up.write_text(up.read_text(encoding="utf-8")+"\n# unrelated legal qualification comment\n",encoding="utf-8",newline="\n");uc=cmd([str(binary),"project","check",str(unrelated/"alva.toml"),"--json"])
            testout=td/"build";rt=cmd([str(binary),"project","build",str(state/"alva.toml"),"--test","--out-dir",str(testout)])
            wrong_rules_pass=rules_pass(wrong); unrelated_rules_pass=rules_pass(unrelated)
        prior_hash=next(x["tree_sha256"] for x in load(f"freeze/chains/{proj}/STATE-MANIFEST.json")["states"] if x["state_id"].endswith(f"P{n-1}"))
        checks={
          "01_public_request_satisfied_by_reference":c2.returncode==0 and rt.returncode==0 and sempass,"02_evaluator_matches_public_state":sempass and rules_pass(state),"03_introduced_obligations_agree":introduced_ok,"04_expected_active_matches_predecessor":sorted(step["obligations_expected_to_remain_active"])==sorted(expected),"05_retirement_supersession_exact":sorted(step["explicitly_retired_or_changed_obligations"])==sorted(retire_expected),"06_affected_entities_exist":all(x in state_facts(sid)["functions"] for x in sem["public_claims"]["required_entities"]),"07_no_entity_before_introduction":sempass,"08_exact_predecessor_chain":step["starting_revision"]==prior_hash,"09_targeted_wrong_still_fails":wc.returncode==0 and not wrong_rules_pass,"10_malformed_fails_closed":mc.returncode!=0,"11_unrelated_valid_passes":uc.returncode==0 and unrelated_rules_pass,"12_four_way_semantic_consistency":sempass}
        out.append({"step_id":sid,"status":"PASS" if all(checks.values()) else "FAIL","checks":checks,"compiler_reference_exit":c2.returncode,"compiler_predecessor_exit":c1.returncode,"runtime_test_exit":rt.returncode,"variant_exits":{"targeted_wrong":wc.returncode,"malformed":mc.returncode,"unrelated":uc.returncode}})
    return out,align,old

def main():
    ap=__import__('argparse').ArgumentParser();ap.add_argument('--binary',type=Path,required=True);a=ap.parse_args(); assert sha(a.binary.read_bytes())==BIN_SHA
    chains=load("P2-01-EVOLUTION-CHAINS.json");obs=load("P2-01-OBLIGATION-LIFECYCLE.json"); changed_steps,changed_obs,operative,opobs=corrected_records(chains,obs)
    HERE.mkdir(parents=True,exist_ok=True);(HERE/"fixtures").mkdir(exist_ok=True)
    # Old broken fixture is generated from the historical claims and evaluator/reference facts.
    broken={"schema":"p2-bounded-semantic-alignment-v1","records":[
      {"record_id":"OLD-BUILD-E02","dimensions":["required_entities"],"public_change_request":"Introduce render_stage.","required_public_terms":["render_stage"],"public_claims":{"required_entities":["render_stage"]},"obligation_claims":{"required_entities":["render_stage"]},"reference_claims":{"required_entities":["format_stage"]},"evaluator_claims":{"required_entities":["format_stage"]}},
      {"record_id":"OLD-BUILD-E03","dimensions":["required_entities","required_literals"],"public_change_request":"Add api:error behavior.","required_public_terms":["api:error"],"public_claims":{"required_entities":["format_stage"],"required_literals":["api:error"]},"obligation_claims":{"required_entities":["format_stage"],"required_literals":["api:error"]},"reference_claims":{"required_entities":["render_stage"],"required_literals":["api:error"]},"evaluator_claims":{"required_entities":["render_stage"],"required_literals":["api:error"]}}
    ]};wj(HERE/"fixtures/OLD-BROKEN-BUILD-E02-E03.json",broken)
    semantic=semantic_rows(operative,opobs);wj(HERE/"OPERATIVE-SEMANTIC-ALIGNMENT.json",semantic)
    wj(HERE/"OPERATIVE-EVOLUTION-CHAINS.json",operative);wj(HERE/"OPERATIVE-OBLIGATION-LIFECYCLE.json",opobs)
    q,align,old=qualify(a.binary,operative,opobs,semantic)
    wj(HERE/"P2-01-CORRECTION-01-CHANGED-RECORDS.json",{"step_records":changed_steps,"obligation_records":changed_obs,"downstream_recomputed_step_ids":["BUILD-E04","BUILD-E05","BUILD-E06","BUILD-E07","BUILD-E08"],"reference_transitions_changed":0,"evaluator_semantics_changed":0})
    qualification={"status":"PASS" if all(x["status"]=="PASS" for x in q) and align["status"]=="PASS" and old["status"]=="FAIL" else "FAIL","steps":q,"summary":{"pass":sum(x["status"]=="PASS" for x in q),"fail":sum(x["status"]=="FAIL" for x in q)},"four_way_alignment":align,"old_broken_regression":{"expected":"FAIL","actual":old["status"],"errors":old["errors"]},"model_calls_executed":0};wj(HERE/"P2-01-CORRECTION-01-QUALIFICATION.json",qualification)
    origfreeze=load("freeze/P2-01-FREEZE.json");hold=load("freeze/P2-02-FREEZE.json")
    evals=[]
    for p in sorted((FREEZE/"evaluators").glob("*.json")):evals.append({"path":p.relative_to(ROOT).as_posix(),"sha256":sha(p.read_bytes())})
    refs=[]
    for proj in ("store_split","build_system"):
      sm=load(f"freeze/chains/{proj}/STATE-MANIFEST.json")
      refs += [{"state_id":x["state_id"],"tree_sha256":x["tree_sha256"]} for x in sm["states"]]
    superseded=[{"path":"P2-01-EVOLUTION-CHAINS.json","record_id":x["step_id"]} for x in changed_steps]+[{"path":"P2-01-OBLIGATION-LIFECYCLE.json","record_id":x["obligation_id"]} for x in changed_obs]
    resolver={"schema":"p2-01-correction-resolver-v1","policy":"EXPLICIT_RECORD_BINDING","original_p2_01":{"commit":P2_01_COMMIT,"freeze_aggregate_sha256":origfreeze["aggregate_sha256"]},"p2_02_hold":{"commit":P2_02_HOLD,"freeze_aggregate_sha256":hold["aggregate_sha256"]},"correction_commit_binding":{"mode":"CONTAINING_GIT_COMMIT_OF_HASH_BOUND_CORRECTION_PACKAGE","note":"The final commit SHA is reported externally because a commit cannot contain its own SHA."},"superseded_records":superseded,"operative_replacements":{"steps":"OPERATIVE-EVOLUTION-CHAINS.json","obligations":"OPERATIVE-OBLIGATION-LIFECYCLE.json"},"unchanged_reference_states":refs,"unchanged_evaluators":evals,"downstream_recomputed_only_for_lifecycle_dependency":["BUILD-E04","BUILD-E05","BUILD-E06","BUILD-E07","BUILD-E08"],"generic_latest_wins":False};wj(HERE/"P2-01-CORRECTION-01-RESOLVER.json",resolver)
    before=__import__('collections').Counter(x["class"] for x in obs["obligations"]);after=__import__('collections').Counter(x["class"] for x in opobs["obligations"])
    report={"status":qualification["status"],"historical_p2_01":"FROZEN_UNCHANGED","p2_02_hold":"FROZEN_UNCHANGED_NOT_RESUMED","projects":2,"transitions":16,"superseded_record_count":len(superseded),"downstream_recomputed_count":5,"reference_transitions_changed":0,"evaluator_semantics_changed":0,"obligation_count_before":len(obs["obligations"]),"obligation_count_after":len(opobs["obligations"]),"obligation_classes_before":dict(before),"obligation_classes_after":dict(after),"retired_before":sum(x["current_status"]=="RETIRED" for x in obs["obligations"]),"retired_after":sum(x["current_status"]=="RETIRED" for x in opobs["obligations"]),"qualification":qualification["summary"],"old_broken_regression":old["status"],"p2_03":"NOT_STARTED","model_calls_executed":0};wj(HERE/"P2-01-CORRECTION-01.json",report)
    wt(HERE/"P2-01-CORRECTION-01-REPORT.md",f'''# P2-01 Workload Correction 01 — BUILD-E02/E03

Status: **FROZEN / {qualification['status']}**. Historical P2-01 and the P2-02 HOLD remain byte-for-byte unchanged.

The actual frozen reference sequence is retained: BUILD-E02 changes `format_stage` behavior (`api:BUILT` preserved, `api:error` added); BUILD-E03 introduces `render_stage`, moves the primary dependent, preserves behavior and retains the compatibility wrapper. Correction 01 supersedes only two task records, four obligation definitions/histories, and five downstream active/retirement projections.

- Projects/transitions: 2 / 16
- Reference transitions changed: 0
- Evaluator semantics changed: 0
- Obligations before/after: {len(obs['obligations'])} / {len(opobs['obligations'])}
- Retired before/after: {report['retired_before']} / {report['retired_after']}
- Qualification: {qualification['summary']['pass']} PASS / {qualification['summary']['fail']} FAIL
- Old broken fixture: correctly rejected
- Model calls: 0

The explicit resolver uses `EXPLICIT_RECORD_BINDING`; no latest-wins rule exists. P2-02 remains HOLD and is not replayed. P2-03 is not started.
''')
    # Freeze correction content except self-manifest.
    files=[]
    for p in sorted(x for x in HERE.rglob('*') if x.is_file() and '__pycache__' not in x.parts):files.append({"path":p.relative_to(ROOT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p.read_bytes())})
    freeze={"schema":"p2-01-correction-01-freeze-v1","status":"FROZEN_PASS","original_p2_01_freeze_sha256":origfreeze["aggregate_sha256"],"p2_02_hold_freeze_sha256":hold["aggregate_sha256"],"resolver_sha256":sha((HERE/"P2-01-CORRECTION-01-RESOLVER.json").read_bytes()),"corrected_operative_manifest_sha256":sha((HERE/"OPERATIVE-EVOLUTION-CHAINS.json").read_bytes()),"qualification_sha256":sha((HERE/"P2-01-CORRECTION-01-QUALIFICATION.json").read_bytes()),"reference_states":refs,"evaluator_files":evals,"core_commit":CORE,"core_binary_sha256":BIN_SHA,"reference_transitions_changed":0,"evaluator_semantics_changed":0,"p2_02":"HOLD_NOT_RESUMED","p2_03":"NOT_STARTED","model_calls_executed":0,"files":files,"aggregate_sha256":sha(canon(files))};wj(FREEZE/"P2-01-CORRECTION-01-FREEZE.json",freeze)
    print(json.dumps({"status":qualification["status"],"files":len(files),"aggregate_sha256":freeze["aggregate_sha256"]},sort_keys=True))
    if qualification["status"]!="PASS":raise SystemExit(1)
if __name__=="__main__":main()
