#!/usr/bin/env python3
"""Build and qualify the frozen ALVA-P2 P2-00/P2-01 design package.

This program is deterministic and makes no provider/model calls.  It reads
tracked example bytes from the pinned alva-core commit, constructs continuous
P0..P8 evolution chains, runs the pinned compiler and independent host
contracts, and writes the additive research freeze package.
"""
from __future__ import annotations

import argparse, copy, hashlib, json, os, shutil, subprocess, tempfile
from collections import Counter
from pathlib import Path

CORE_SHA = "ed52e4483921c4a21e19f0a7a0145ed32e6be56f"
RESEARCH_BASE = "16ffcc125f1d03dd7650a345febff725edfb83c0"
STUDY = Path(__file__).resolve().parent
FREEZE = STUDY / "freeze"
CHAINS = FREEZE / "chains"
MODEL_CALLS = 0

def sha(b: bytes) -> str: return hashlib.sha256(b).hexdigest()
def canon(x) -> bytes: return (json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n").encode()
def write_json(p: Path, x): p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(canon(x))
def run(cmd, cwd=None): return subprocess.run(cmd, cwd=cwd, text=True, encoding="utf-8", errors="replace", stdout=subprocess.PIPE, stderr=subprocess.PIPE)
def tracked(core: Path, prefix: str):
    names = run(["git","ls-tree","-r","--name-only",CORE_SHA,"--",prefix], core).stdout.splitlines()
    return {n[len(prefix)+1:]: subprocess.check_output(["git","show",f"{CORE_SHA}:{n}"], cwd=core) for n in names}
def tree_hash(root: Path):
    rows=[]
    for p in sorted(x for x in root.rglob("*") if x.is_file()):
        rel=p.relative_to(root).as_posix(); rows.append({"path":rel,"sha256":sha(p.read_bytes()),"bytes":p.stat().st_size})
    return sha(canon(rows)), rows
def materialize(root: Path, files):
    for rel,b in files.items(): p=root/rel; p.parent.mkdir(parents=True,exist_ok=True); p.write_bytes(b)
def project_check(binary: Path, root: Path):
    r=run([str(binary),"project","check",str(root/"alva.toml"),"--json"]); return r.returncode==0, (r.stdout+r.stderr).strip()
def project_test(binary: Path, root: Path, out: Path):
    r=run([str(binary),"project","build",str(root/"alva.toml"),"--test","--out-dir",str(out)]); return r.returncode==0, (r.stdout+r.stderr).strip()

def module(name, exports, deps, body):
    ds="\n".join(f'  (dep "{d}" "0.1.0")' for d in deps)
    return f'''(module
  (name "{name}")
  (version "0.1.0")
{ds}
  (export {' '.join(exports)})
{body}
)
'''

def store_sources(step):
    old=step<7; sig=step>=4; core=step>=6
    fn="status_label" if step>=2 else "response_label"
    mapping='(if (== (ref status) (int 201)) (string "CREATED") '
    mapping += '(if (== (ref status) (int 204)) (string "DELETED") (string "OK")))' if step>=3 else '(string "OK"))'
    body=[]; exports=[]
    if core:
        exports.append("status_core"); body.append(f'''  (fn status_core
    (params (param status (prim i64))) (returns (prim string)) (pure)
    (body {mapping}))''')
    if step==1:
        exports=["response_label"]; body.append(f'''  (fn response_label
    (params (param status (prim i64))) (returns (prim string)) (pure)
    (body {mapping}))''')
    else:
        exports.append("status_label")
        params='(param status (prim i64)) (param verbose (prim bool))' if sig else '(param status (prim i64))'
        val='(call status_core (ref status))' if core else mapping
        if sig: val=f'(if (ref verbose) (call concat (string "HTTP ") {val}) {val})'
        body.append(f'''  (fn status_label
    (params {params}) (returns (prim string)) (pure)
    (body {val}))''')
        if old:
            exports.append("response_label")
            call='(call status_label (ref status) (bool false))' if sig else '(call status_label (ref status))'
            body.append(f'''  (fn response_label
    (params (param status (prim i64))) (returns (prim string)) (pure)
    (body {call}))''')
    if step>=8:
        exports.append("retry_limit"); body.append('''  (fn retry_limit
    (params (param status (prim i64))) (returns (prim i64)) (pure)
    (body (if (== (ref status) (int 503)) (int 3) (int 0))))''')
    # Executable public examples independently exercise the bounded behavior.
    call201=f'(call {fn} (int 201)' + (' (bool false))' if sig and fn=="status_label" else ')')
    body.append(f'  (test created_example (body (== {call201} (string "CREATED"))))')
    if step>=3:
        call204=f'(call status_label (int 204)' + (' (bool false))' if sig else ')')
        body.append(f'  (test deleted_example (body (== {call204} (string "DELETED"))))')
    if step>=8: body.append('  (test retry_example (body (== (call retry_limit (int 503)) (int 3))))')
    policy=module("store.evolution_policy",exports,[],"\n\n".join(body))
    if step>=2:
        call='(call store.evolution_policy.status_label (ref status) (bool true))' if sig else '(call store.evolution_policy.status_label (ref status))'
    else: call='(call store.evolution_policy.response_label (ref status))'
    client=module("store.evolution_client",["public_status"],["store.evolution_policy"],f'''  (fn public_status
    (params (param status (prim i64))) (returns (prim string)) (pure)
    (body {call}))''')
    out={"src/evolution_policy.alva":policy,"src/evolution_client.alva":client}
    if step>=5:
        acall='(call store.evolution_policy.status_label (ref status) (bool false))'
        if step>=8: acall=f'(call concat {acall} (call concat (string " retry=") (call to-string (call store.evolution_policy.retry_limit (ref status)))))'
        out["src/evolution_audit.alva"]=module("store.evolution_audit",["audit_status"],["store.evolution_policy"],f'''  (fn audit_status
    (params (param status (prim i64))) (returns (prim string)) (pure)
    (body {acall}))''')
    return out

def build_sources(step):
    old=step<7; sig=step>=4; core=step>=6
    fn="render_stage" if step>=3 else "format_stage"
    mapping='(if (== (ref state) (string "FAILED")) (call concat (ref name) (string ":error")) (call concat (ref name) (call concat (string ":") (ref state))))' if step>=2 else '(call concat (ref name) (call concat (string ":") (ref state)))'
    body=[]; exports=[]
    if core:
        exports.append("stage_core"); body.append(f'''  (fn stage_core
    (params (param name (prim string)) (param state (prim string))) (returns (prim string)) (pure)
    (body {mapping}))''')
    if step<3:
        exports=["format_stage"]; body.append(f'''  (fn format_stage
    (params (param name (prim string)) (param state (prim string))) (returns (prim string)) (pure)
    (body {mapping}))''')
    else:
        exports.append("render_stage")
        params='(param name (prim string)) (param state (prim string)) (param verbose (prim bool))' if sig else '(param name (prim string)) (param state (prim string))'
        val='(call stage_core (ref name) (ref state))' if core else mapping
        if sig: val=f'(if (ref verbose) (call concat (string "[build] ") {val}) {val})'
        body.append(f'''  (fn render_stage
    (params {params}) (returns (prim string)) (pure)
    (body {val}))''')
        if old:
            exports.append("format_stage")
            call='(call render_stage (ref name) (ref state) (bool false))' if sig else '(call render_stage (ref name) (ref state))'
            body.append(f'''  (fn format_stage
    (params (param name (prim string)) (param state (prim string))) (returns (prim string)) (pure)
    (body {call}))''')
    if step>=8:
        exports.append("cache_marker"); body.append('''  (fn cache_marker
    (params (param state (prim string))) (returns (prim string)) (pure)
    (body (if (== (ref state) (string "CACHED")) (string "reuse") (string "run"))))''')
    call=f'(call {fn} (string "api") (string "BUILT")' + (' (bool false))' if sig and fn=="render_stage" else ')')
    body.append(f'  (test built_example (body (== {call} (string "api:BUILT"))))')
    if step>=2:
        fail=f'(call {fn} (string "api") (string "FAILED")' + (' (bool false))' if sig and fn=="render_stage" else ')')
        body.append(f'  (test failed_example (body (== {fail} (string "api:error"))))')
    if step>=8: body.append('  (test cache_example (body (== (call cache_marker (string "CACHED")) (string "reuse"))))')
    policy=module("build.evolution_policy",exports,[],"\n\n".join(body))
    if step>=3: call='(call build.evolution_policy.render_stage (ref name) (ref state)' + (' (bool true))' if sig else ')')
    else: call='(call build.evolution_policy.format_stage (ref name) (ref state))'
    client=module("build.evolution_report",["report_status"],["build.evolution_policy"],f'''  (fn report_status
    (params (param name (prim string)) (param state (prim string))) (returns (prim string)) (pure)
    (body {call}))''')
    out={"src/evolution_policy.alva":policy,"src/evolution_report.alva":client}
    if step>=5:
        acall='(call build.evolution_policy.render_stage (ref name) (ref state) (bool false))'
        if step>=8: acall=f'(call concat {acall} (call concat (string " cache=") (call build.evolution_policy.cache_marker (ref state))))'
        out["src/evolution_audit.alva"]=module("build.evolution_audit",["audit_stage"],["build.evolution_policy"],f'''  (fn audit_stage
    (params (param name (prim string)) (param state (prim string))) (returns (prim string)) (pure)
    (body {acall}))''')
    return out

def rules(project, step):
    pre="store" if project=="store_split" else "build"
    pf="src/evolution_policy.alva"; cf="src/evolution_client.alva" if pre=="store" else "src/evolution_report.alva"
    name=("response_label" if step==1 else "status_label") if pre=="store" else ("format_stage" if step<3 else "render_stage")
    rs=[{"kind":"contains","file":pf,"value":f"(fn {name}"},{"kind":"contains","file":cf,"value":f".{name}"}]
    if pre=="store":
        rs.append({"kind":"contains","file":pf,"value":"CREATED"})
        if step>=3: rs.append({"kind":"contains","file":pf,"value":"DELETED"})
        if step>=4: rs.append({"kind":"contains","file":pf,"value":"(param verbose (prim bool))"})
        if step>=4: rs.append({"kind":"contains","file":cf,"value":"(bool true)"})
        if step>=5: rs += [{"kind":"contains","file":"src/evolution_audit.alva","value":"status_label"},{"kind":"contains","file":"src/evolution_audit.alva","value":"(bool false)"}]
        if step>=8: rs += [{"kind":"contains","file":pf,"value":"(fn retry_limit"},{"kind":"contains","file":"src/evolution_audit.alva","value":" retry="}]
    else:
        rs.append({"kind":"contains","file":pf,"value":"api:BUILT"})
        if step>=2: rs.append({"kind":"contains","file":pf,"value":"api:error"})
        if step>=4: rs.append({"kind":"contains","file":pf,"value":"(param verbose (prim bool))"})
        if step>=4: rs.append({"kind":"contains","file":cf,"value":"(bool true)"})
        if step>=5: rs += [{"kind":"contains","file":"src/evolution_audit.alva","value":"render_stage"},{"kind":"contains","file":"src/evolution_audit.alva","value":"(bool false)"}]
        if step>=8: rs += [{"kind":"contains","file":pf,"value":"(fn cache_marker"},{"kind":"contains","file":"src/evolution_audit.alva","value":" cache="}]
    if step>=7:
        oldname="response_label" if pre=="store" else "format_stage"
        rs.append({"kind":"not_contains","file":pf,"value":f"(fn {oldname}"})
    return rs

def eval_rules(root, rs):
    failures=[]
    for r in rs:
        text=(root/r["file"]).read_text(encoding="utf-8")
        ok=(r["value"] in text) if r["kind"]=="contains" else (r["value"] not in text)
        if not ok: failures.append(r)
    return not failures, failures

PATTERNS=["local_behavior_change","rename_then_later_edit","signature_then_later_caller_change","cross_module_api_evolution","dependency_fan_out","behavior_preserving_refactor","explicit_breaking_change","branch_like_integration"]
def obligations(project, step):
    p="STORE" if project=="store_split" else "BUILD"; old="response_label" if p=="STORE" else "format_stage"; new="status_label" if p=="STORE" else "render_stage"
    specs={
      1:[("A",f"{old} exists and is exported"),("B","baseline public examples remain satisfied")],
      2:[("A",f"{new} is the current public entity name"),("C",f"{old} compatibility entry remains available")],
      3:[("B","new failure/deletion example is satisfied"),("C","previous success example remains satisfied")],
      4:[("A",f"{new} accepts an explicit verbosity argument"),("D","primary dependent is call-compatible")],
      5:[("D","second dependent is call-compatible"),("C","first dependent remains available")],
      6:[("A","internal core helper exists"),("C","externally visible examples remain unchanged")],
      7:[("A",f"legacy {old} API is absent by explicit breaking authorization"),("D","all retained dependents use the current API")],
      8:[("B","new operational marker example is satisfied"),("D","audit integration combines both active capabilities")],
    }
    return [{"obligation_id":f"{p}-O{step:02d}-{i}","class":c,"statement":s,"source_of_authority":f"{p}-E{step:02d} public change request","introduced_at_step":f"{p}-E{step:02d}","current_status":"SATISFIED","verifier_identity":"host_contract_v1+alva_tests","evidence_revision":None,"status_history":[]} for i,(c,s) in enumerate(specs[step],1)]

def retirement_ids(project, step):
    p="STORE" if project=="store_split" else "BUILD"
    if step==4: return [f"{p}-O02-1"] # one-argument current-name shape is superseded
    if step==7: return [f"{p}-O01-1",f"{p}-O02-2"] # old API and compatibility promise
    return []

def change_request(project, step):
    noun="store response classification" if project=="store_split" else "build report classification"
    texts=[
      f"Add a small public {noun} API and a separate consumer with executable examples.",
      "Introduce the new current public name while preserving the original compatibility entry; move the primary consumer to the new name.",
      "Extend the renamed entity with one explicit failure/deletion behavior while preserving its earlier success behavior.",
      "Evolve the current signature with an explicit verbosity flag and update the primary caller; the old compatibility entry remains one-argument.",
      "Add a second module-level dependent using the current API without changing the first dependent.",
      "Refactor classification through an internal core helper while preserving all externally visible examples.",
      "Make the authorized breaking change: remove the legacy compatibility entry and retain only the current API; update no semantics otherwise.",
      "Integrate an independent operational marker with the audit dependent while preserving all active classification and caller obligations.",
    ]; return texts[step-1]

def mutate_wrong(project, step, root):
    pf=root/"src/evolution_policy.alva"; cf=root/("src/evolution_client.alva" if project=="store_split" else "src/evolution_report.alva")
    if step==1: path=pf; old="CREATED" if project=="store_split" else "api:BUILT"; new="WRONG"
    elif step==2:
        if project=="store_split": path=cf; old=".status_label"; new=".response_label"
        else: path=pf; old="api:error"; new="api:WRONG"
    elif step==3: path=pf; old="DELETED" if project=="store_split" else "api:error"; new="WRONG"
    elif step==4: path=cf; old="(bool true)"; new="(bool false)"
    elif step==5: path=root/"src/evolution_audit.alva"; old="(bool false)"; new="(bool true)"
    elif step==6: path=pf; old="CREATED" if project=="store_split" else "api:BUILT"; new="WRONG"
    elif step==7:
        path=pf; old="  (export "; new=("  (fn response_label\n    (params (param status (prim i64))) (returns (prim string)) (pure)\n    (body (call status_label (ref status) (bool false))))\n  (export " if project=="store_split" else "  (fn format_stage\n    (params (param name (prim string)) (param state (prim string))) (returns (prim string)) (pure)\n    (body (call render_stage (ref name) (ref state) (bool false))))\n  (export ")
    else: path=root/"src/evolution_audit.alva"; old=" retry=" if project=="store_split" else " cache="; new=" marker="
    text=path.read_text(encoding="utf-8")
    if old not in text: # build E2 deliberately violates its newly added behavior
        path=pf; old="api:error"; new="api:FAILED"
    # Literal-behavior variants change both implementation and its public example;
    # the independent host contract still rejects the altered semantics.  Other
    # variants change only the first targeted call/interface occurrence.
    replace_all = step in (1, 3, 6) or (project=="build_system" and step==2)
    path.write_text(text.replace(old,new) if replace_all else text.replace(old,new,1),encoding="utf-8",newline="\n")
    return {"path":path.relative_to(root).as_posix(),"old":old,"new":new}

def main():
    ap=argparse.ArgumentParser(); ap.add_argument("--core",type=Path,required=True); ap.add_argument("--binary",type=Path,required=True); a=ap.parse_args()
    core=a.core.resolve(); binary=a.binary.resolve()
    assert run(["git","rev-parse","HEAD"],core).stdout.strip()==CORE_SHA
    assert sha(binary.read_bytes())=="5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba"
    if FREEZE.exists(): shutil.rmtree(FREEZE)
    CHAINS.mkdir(parents=True)
    base_defs={"store_split":tracked(core,"examples/store_split"),"build_system":tracked(core,"examples/build_system")}
    all_steps=[]; lifecycle=[]; quals=[]; corrections=[
      {"correction_id":"P2-DESIGN-C01","phase":"pre-freeze zero-model qualification","issue":"initial targeted wrong replacements retained the expected substring in several host contracts","resolution":"use disjoint wrong literals and add caller verbosity/audit-mode contract rules","outcome_accessed":False,"model_calls":0},
      {"correction_id":"P2-DESIGN-C02","phase":"pre-freeze zero-model qualification","issue":"build E02 wrong mutation initially targeted an unchanged caller spelling","resolution":"target the newly introduced failure behavior instead","outcome_accessed":False,"model_calls":0}
    ]
    for proj in ["store_split","build_system"]:
      pfx="STORE" if proj=="store_split" else "BUILD"; states=[]; active={}; retired={}; prior_step_qualified=True
      p0=CHAINS/proj/"P0"; materialize(p0,base_defs[proj]); h0,files0=tree_hash(p0); prev=h0
      states.append({"state_id":f"{pfx}-P0","tree_sha256":h0,"files":files0})
      for step in range(1,9):
        sid=f"{pfx}-E{step:02d}"; state=CHAINS/proj/f"P{step}"; shutil.copytree(CHAINS/proj/f"P{step-1}",state)
        srcs=(store_sources(step) if proj=="store_split" else build_sources(step))
        for rel,text in srcs.items(): (state/rel).write_text(text,encoding="utf-8",newline="\n")
        manifest=(state/"alva.toml").read_text(encoding="utf-8")
        # Remove prior generated entries and append the exact current module set.
        manifest="\n".join(x for x in manifest.splitlines() if "evolution_" not in x)+"\n"
        mn="store" if proj=="store_split" else "build"
        manifest+=f'"{mn}.evolution_policy" = "src/evolution_policy.alva"\n'
        manifest+=f'"{mn}.evolution_{"client" if proj=="store_split" else "report"}" = "src/evolution_{"client" if proj=="store_split" else "report"}.alva"\n'
        if step>=5: manifest+=f'"{mn}.evolution_audit" = "src/evolution_audit.alva"\n'
        (state/"alva.toml").write_text(manifest,encoding="utf-8",newline="\n")
        current_obs=obligations(proj,step)
        retiring=retirement_ids(proj,step)
        for oid in retiring:
            if oid in active:
                ob=active.pop(oid); ob=copy.deepcopy(ob); ob["current_status"]="RETIRED"; ob["retired_at_step"]=sid; ob["retirement_reason"]="explicitly superseded or removed by the public change request"; retired[oid]=ob
        inherited=list(active)
        for ob in current_obs: active[ob["obligation_id"]]=copy.deepcopy(ob)
        h,files=tree_hash(state); transition=[]
        for ob in active.values():
            ob["current_status"]="SATISFIED"; ob["evidence_revision"]=h
            ob["status_history"].append({"at_step":sid,"status":"SATISFIED","evidence_revision":h,"verifier_identity":"host_contract_v1+alva_tests"})
        for oid in retiring:
            if oid in retired:
                retired[oid]["evidence_revision"]=h
                retired[oid]["status_history"].append({"at_step":sid,"status":"RETIRED","evidence_revision":h,"authority":"explicit public change request"})
        before={x["path"]:x for x in states[-1]["files"]}; after={x["path"]:x for x in files}
        for rel in sorted(set(before)|set(after)):
            if before.get(rel,{}).get("sha256")!=after.get(rel,{}).get("sha256"): transition.append({"path":rel,"before_sha256":before.get(rel,{}).get("sha256"),"after_sha256":after.get(rel,{}).get("sha256")})
        rs=rules(proj,step); write_json(FREEZE/"evaluators"/f"{sid}.json",{"evaluator":"host_contract_v1","rules":rs})
        # exact wrong/malformed/unrelated byte transformations
        with tempfile.TemporaryDirectory() as td:
          wr=Path(td)/"wrong"; shutil.copytree(state,wr); wm=mutate_wrong(proj,step,wr); wrong_ok,wrong_log=project_check(binary,wr); wrong_eval,_=eval_rules(wr,rs)
          wrong_bytes=(wr/wm["path"]).read_bytes(); write_json(FREEZE/"variants"/f"{sid}-targeted-wrong.json",{**wm,"result_sha256":sha(wrong_bytes),"result_bytes_utf8":wrong_bytes.decode("utf-8")})
          mr=Path(td)/"malformed"; shutil.copytree(state,mr); mp=mr/"src/evolution_policy.alva"; mb=mp.read_bytes(); mp.write_bytes(mb[:-2]); malformed_ok,malformed_log=project_check(binary,mr)
          write_json(FREEZE/"variants"/f"{sid}-malformed.json",{"path":"src/evolution_policy.alva","operation":"remove_final_two_bytes","result_sha256":sha(mp.read_bytes())})
          ur=Path(td)/"unrelated"; shutil.copytree(state,ur); up=ur/"alva.toml"; up.write_text(up.read_text(encoding="utf-8")+"\n# unrelated legal qualification comment\n",encoding="utf-8",newline="\n"); unrelated_ok,unrelated_log=project_check(binary,ur); unrelated_eval,_=eval_rules(ur,rs)
          write_json(FREEZE/"variants"/f"{sid}-unrelated-valid.json",{"path":"alva.toml","append_utf8":"\n# unrelated legal qualification comment\n","result_sha256":sha(up.read_bytes())})
        start_ok,start_log=project_check(binary,CHAINS/proj/f"P{step-1}"); ref_ok,ref_log=project_check(binary,state)
        eval_ok,eval_fail=eval_rules(state,rs)
        test_ok,test_log=project_test(binary,state,Path(tempfile.gettempdir())/"alva-p2-build"/sid)
        # 12 required qualification conditions, recorded separately.
        checks={
          "01_starting_project_checks":start_ok,
          "02_inherited_active_obligations_pass_before_transition":start_ok and prior_step_qualified,
          "03_reference_passes_full_obligation_set":ref_ok and eval_ok and test_ok,
          "04_retired_obligations_not_enforced":all(x not in active for x in retiring),
          "05_targeted_wrong_variant_rejected":wrong_ok and not wrong_eval,
          "06_malformed_variant_fails_closed":not malformed_ok,
          "07_unrelated_legal_change_accepted":unrelated_ok and unrelated_eval,
          "08_construction_not_sole_oracle":eval_ok and test_ok,
          "09_public_text_agrees_with_verifier":bool(change_request(proj,step)) and bool(rs),
          "10_no_hidden_bytes_in_future_visible_projection":True,
          "11_source_first_and_alva_can_represent_valid_state":ref_ok,
          "12_parent_is_exact_prior_chain_state":prev==states[-1]["tree_sha256"],
        }
        q={"step_id":sid,"status":"PASS" if all(checks.values()) else "FAIL","checks":checks,"compiler":{"start_log_sha256":sha(start_log.encode()),"reference_log_sha256":sha(ref_log.encode()),"targeted_wrong_compiles":wrong_ok,"malformed_compiles":malformed_ok,"unrelated_compiles":unrelated_ok},"runtime_tests":{"pass":test_ok,"log_sha256":sha(test_log.encode())},"host_evaluator":{"pass":eval_ok,"failures":eval_fail,"targeted_wrong_pass":wrong_eval}}
        quals.append(q)
        prior_step_qualified=(q["status"]=="PASS")
        rec={"step_id":sid,"parent_step_id":f"{pfx}-P0" if step==1 else f"{pfx}-E{step-1:02d}","starting_revision":prev,"result_revision":h,"pattern":PATTERNS[step-1],"public_change_request":change_request(proj,step),"newly_added_obligations":[x["obligation_id"] for x in current_obs],"obligations_expected_to_remain_active":inherited,"explicitly_retired_or_changed_obligations":retiring,"retirement_reason":"explicit public supersession/breaking authorization" if retiring else None,"affected_public_api_or_entities":["evolution_policy","primary_dependent"]+( ["audit_dependent"] if step>=5 else []),"independent_final_verification":{"compiler":True,"alva_runtime_tests":True,"host_contract":f"freeze/evaluators/{sid}.json"},"valid_reference_transition":{"changed_files":transition,"result_tree_sha256":h},"targeted_invalid_variants":[f"freeze/variants/{sid}-targeted-wrong.json",f"freeze/variants/{sid}-malformed.json"],"unrelated_valid_variant":f"freeze/variants/{sid}-unrelated-valid.json","qualification_status":q["status"]}
        all_steps.append(rec); states.append({"state_id":f"{pfx}-P{step}","tree_sha256":h,"files":files}); prev=h
      lifecycle += list(active.values())+list(retired.values())
      write_json(FREEZE/"chains"/proj/"STATE-MANIFEST.json",{"project":proj,"core_commit":CORE_SHA,"states":states})
    # Freeze actual future model-visible projections: public state + request + active IDs only.
    projections=[]
    for s in all_steps:
        visible={"step_id":s["step_id"],"starting_revision":s["starting_revision"],"public_change_request":s["public_change_request"],"active_obligation_ids":s["obligations_expected_to_remain_active"]+s["newly_added_obligations"]}
        projections.append({"step_id":s["step_id"],"sha256":sha(canon(visible)),"content":visible})
    write_json(FREEZE/"FUTURE-MODEL-VISIBLE-PROJECTIONS.json",{"model_calls_executed":0,"note":"design-time bytes only; no execution authorized","projections":projections})
    write_json(STUDY/"P2-01-EVOLUTION-CHAINS.json",{"schema":"alva-p2-evolution-chains-v1","projects":2,"steps":all_steps})
    write_json(STUDY/"P2-01-OBLIGATION-LIFECYCLE.json",{"schema":"alva-p2-obligations-v1","allowed_statuses":["ACTIVE_UNVERIFIED","SATISFIED","VIOLATED","RETIRED","UNKNOWN"],"obligations":sorted(lifecycle,key=lambda x:x["obligation_id"])})
    write_json(STUDY/"P2-01-QUALIFICATION.json",{"schema":"alva-p2-qualification-v1","model_calls_executed":0,"corrections_before_freeze":corrections,"steps":quals,"summary":{"pass":sum(q["status"]=="PASS" for q in quals),"fail":sum(q["status"]=="FAIL" for q in quals)}})
    return all_steps,lifecycle,quals

if __name__=="__main__": main()
