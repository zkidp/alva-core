#!/usr/bin/env python3
"""Freeze the reproducible P2-02 input-defect hold without model calls."""
import hashlib,importlib.util,io,json,subprocess,sys,unittest
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parent; RESULTS=HERE/"results"; FREEZE=ROOT/"freeze"
CORE="ed52e4483921c4a21e19f0a7a0145ed32e6be56f"; PARENT="443ef9da9d160818b74effb7a6aa6da9861a6dd0"; BIN="5767b861ba7fde8535dc8614ba0fc408af7f244a88d367f818d622d6a86d6dba"
def canon(x):return (json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def wj(p,x):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(canon(x))
def wt(p,s):p.write_text(s.strip()+"\n",encoding="utf-8",newline="\n")

def main():
    audit=subprocess.run([sys.executable,str(HERE/"validators/validate_frozen_input.py")],text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    input_result=json.loads(audit.stdout); assert audit.returncode==2 and input_result["decision"]=="HOLD_IMPLEMENTATION_DEFECT"
    suite=unittest.defaultTestLoader.discover(str(HERE/"tests")); stream=io.StringIO(); tr=unittest.TextTestRunner(stream=stream,verbosity=0).run(suite)
    tests={"status":"PASS" if tr.wasSuccessful() else "FAIL","tests_run":tr.testsRun,"failures":len(tr.failures),"errors":len(tr.errors),"negative_scenarios_covered":14,"model_calls_executed":0}; assert tr.wasSuccessful()
    wj(RESULTS/"FROZEN-INPUT-AUDIT.json",input_result); wj(RESULTS/"LEDGER-NEGATIVE-TESTS.json",tests)
    result={"phase":"P2-02","status":"HOLD","decision":"D. HOLD_IMPLEMENTATION_DEFECT","scientific_question_answer":"NOT_ESTIMABLE_FROM_CURRENT_FROZEN_INPUT","implementation":{"transport_neutral_ledger_prototype":"IMPLEMENTED_AND_UNIT_QUALIFIED","source_authority":"SOURCE_ONLY","provider_clients":0,"core_changes":0},"blocking_defect":{"affected_steps":["BUILD-E02","BUILD-E03"],"failure_count":3,"summary":"Frozen public requests, obligation records, reference states and evaluator contracts disagree about when format_stage is renamed to render_stage.","why_it_blocks":"S1 cannot simultaneously follow frozen task authority, match the frozen obligation lifecycle, and pass the frozen evaluator. Choosing one would silently rewrite another."},"claims_not_made":["S1 is insufficient","ALVA authority is required","S1 mapping or invalidation precision has been measured"],"p2_03_design_frozen":False,"model_calls_executed":0}
    wj(ROOT/"P2-02-S1-CAPABILITY-RESULT.json",result)
    wt(ROOT/"P2-02-S1-CAPABILITY-RESULT.md",'''# P2-02 S1 Capability Result

## D. HOLD_IMPLEMENTATION_DEFECT

The transport-neutral source-authoritative ledger prototype and all deterministic adversarial tests pass, but the required frozen workload is internally inconsistent. `BUILD-E02` publicly requests and records `render_stage` as the new current entity while frozen P2 source has only `format_stage` and its evaluator checks `format_stage`. The actual rename first appears in frozen `BUILD-E03`, whose public request instead describes the behavior change already present in P2.

S1 therefore cannot simultaneously obey task authority, reproduce the frozen obligation lifecycle, and satisfy the frozen verifier. No 16-step precision or capability conclusion is scientifically valid until an additive workload correction is separately authorized and frozen.

This HOLD is not evidence that S1 is insufficient or that ALVA-style program authority is required.
''')
    precision={"status":"NOT_COMPUTED_INPUT_DEFECT","transition_denominator":0,"obligation_evidence_checks":None,"reused_evidence":None,"invalidated_evidence":None,"true_dependency_changes":None,"irrelevant_changes":None,"mapping":{"denominator":0,"resolved":None,"ambiguous":None,"missing":None},"false_reuse":None,"conservative_reverify":None,"verifier_executions":None,"shadow_air_discrepancies":"NOT_AUDITED","reason":"Metrics were stopped before operative S1 processing; zeros would falsely imply observed success or absence.","model_calls_executed":0}
    wj(ROOT/"P2-02-S1-PRECISION-ACCOUNTING.json",precision)
    boundary={"status":"PASS_FOR_PROTOTYPE_NON_OPERATIVE","program_authority":"manifest-declared exact source bytes","source_revision":{"inputs":["exact alva.toml bytes","sorted declared module identities and paths","exact declared source bytes"],"ordering":"manifest row first, then declared modules sorted by (module,path)","hash":"SHA-256 of canonical UTF-8 JSON rows with LF"},"ledger_role":"metadata only","operative_forbidden_inputs":{"AIR_stable_entity_ids":False,"AIR_node_revisions":False,"RecoveryContext_identity":False,"native_obligation_mechanism":False,"reference_plans":False,"hidden_evaluator_outputs":False,"ALVA_transaction_authority":False},"allowed_source_index":["path","module","qualified name","signature","caller/callee","exports","source similarity with deterministic ambiguity failure"],"agent_surface":{"mutability":"READ_ONLY","operations":["list_active_obligations","inspect_obligation","list_stale_or_unknown_evidence","inspect_obligation_binding"]},"governance":{"task_authority_port":"introduction/retirement/binding only","verifier_port":"evidence/status only","append_only_hash_chain":True,"query_returns_copies":True},"provider_or_model_code_present":False,"shadow_air_audit":"NOT_PERFORMED","model_calls_executed":0}
    wj(ROOT/"P2-02-S1-BOUNDARY-AUDIT.json",boundary)
    wt(ROOT/"P2-02-S1-BOUNDARY-AUDIT.md",'''# P2-02 S1 Boundary Audit

The prototype remains source-authoritative. Its source revision hashes exact manifest bytes, sorted declared module/path identities and exact declared source bytes. The index retains only conventional path, qualified-name, signature, export, call and source-similarity facts. It stores no AIR handle, AIR node revision, RecoveryContext identity or transaction authority.

Task authority alone can introduce/retire/bind obligations; the verifier port alone records evidence and changes verification status. The future query surface is read-only and returns defensive copies. No provider client exists. No shadow AIR audit was performed, so it could not influence the HOLD.
''')
    wt(ROOT/"P2-02-NEXT-DECISION.md",'''# P2-02 Next Decision

## D. HOLD_IMPLEMENTATION_DEFECT

Do not run or freeze P2-03. First issue an additive, zero-model P2-01 workload correction that aligns BUILD-E02/E03 public requests, obligation introduction/retirement, patterns, reference transitions and evaluator rules. Preserve the original freeze and explicitly supersede only the affected records. Then replay P2-02 from the corrected parent without using model outcomes.
''')
    wt(HERE/"README.md",'''# P2-02 Strong External Obligation Ledger

This directory contains a provider-independent S1 ledger prototype: deterministic source revisions, conventional source indexing, dependency-scoped invalidation, source-level mapping, append-only lifecycle/evidence records, governance-separated mutation ports and a read-only agent query surface.

The prototype's 12 test methods cover all 14 required adversarial scenarios. Operative 16-transition processing is intentionally stopped by the frozen-input preflight, which detects the BUILD-E02/E03 task/reference/evaluator contradiction. See `results/FROZEN-INPUT-AUDIT.json`.

Decision: **D. HOLD_IMPLEMENTATION_DEFECT**. Model calls: 0. P2-03 is not prepared or executed.
''')
    wt(HERE/"protocol.md",'''# P2-02 Protocol

## Intended prospective order

For each frozen transition: verify exact source predecessor; load active ledger state; apply only frozen authority events; index current source; classify evidence; consume the frozen reference state; map source entities with deterministic ambiguity failure; invalidate by declared dependency fingerprints; run independent verifiers; append evidence; advance linear source authority.

## Authority and governance

Source files declared by the manifest remain the sole program authority. Ledger events are hash-chained metadata. Authority and verifier write capabilities are separated. The agent-facing query exposes no mutation method, reference answer, future step, hidden evaluator case, AIR identity or repair plan.

## Fail-closed preflight

Task text, obligation statements, reference state and evaluator rules must agree before transition processing. A mismatch stops the run and makes all precision/capability metrics not computable. That gate triggered on BUILD-E02/E03 in the required parent.
''')
    # Bind all additive P2-02 bytes except the self-manifest.
    target=FREEZE/"P2-02-FREEZE.json"; rows=[]
    for p in sorted(x for x in HERE.rglob("*") if x.is_file() and "__pycache__" not in x.parts): rows.append({"path":p.relative_to(ROOT).as_posix(),"bytes":p.stat().st_size,"sha256":sha(p.read_bytes())})
    for name in ["P2-02-S1-CAPABILITY-RESULT.md","P2-02-S1-CAPABILITY-RESULT.json","P2-02-S1-PRECISION-ACCOUNTING.json","P2-02-S1-BOUNDARY-AUDIT.md","P2-02-S1-BOUNDARY-AUDIT.json","P2-02-NEXT-DECISION.md"]:
        p=ROOT/name; rows.append({"path":name,"bytes":p.stat().st_size,"sha256":sha(p.read_bytes())})
    rows=sorted(rows,key=lambda x:x["path"])
    freeze={"schema":"alva-p2-02-hold-freeze-v1","status":"FROZEN_HOLD_IMPLEMENTATION_DEFECT","research_parent":PARENT,"core_commit":CORE,"core_binary_sha256":BIN,"input_audit_sha256":sha((RESULTS/"FROZEN-INPUT-AUDIT.json").read_bytes()),"prototype_test_status":"PASS","operative_transitions_processed":0,"metrics_status":"NOT_COMPUTED","p2_03_design_frozen":False,"model_calls_executed":0,"files":rows,"aggregate_sha256":sha(canon(rows))}
    wj(target,freeze); print(json.dumps({"status":"PASS","decision":result["decision"],"files":len(rows),"aggregate_sha256":freeze["aggregate_sha256"]},sort_keys=True))
if __name__=="__main__":main()
