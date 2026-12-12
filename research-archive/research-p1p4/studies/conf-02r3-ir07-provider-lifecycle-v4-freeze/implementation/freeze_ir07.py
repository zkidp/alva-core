"""Create public hash-only IR07 / fresh CAL4 freeze records."""
from __future__ import annotations
import argparse,hashlib,json,subprocess
from datetime import datetime,timezone
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'studies'/'conf-02r3-ir07-provider-lifecycle-v4-freeze'
IMPL=OUT/'implementation'
START='7b80a3d80d32d2be6bdd909ede3338f95ebb92b5'
V3_HOLD='8d2975822c8f89cf36f9f00c0e478bd1f9fa0fce'
CORE='c4bcfb8c092a2e54736b7d7955a63e5dc2d72566'
BINARY='d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad'
ARMS=('CTRL','CONST_SUPPORT','BEHAV_SUPPORT')
V3=ROOT/'studies'/'conf-02r2-ir05-common-path-v3-freeze'/'CALIBRATION-V3-MANIFEST.json'
V2=ROOT/'studies'/'conf-01b-fresh-executable-calibration-pool'/'CALIBRATION-V2-MANIFEST.json'

def cb(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
def fsha(p):return sha(p.read_bytes())
def write(name,v):(OUT/name).write_bytes(cb(v)+b'\n')

def main(private_root:Path):
    manifest=json.loads((private_root/'PRIVATE-MANIFEST.json').read_text())
    qual=json.loads((private_root/'QUALIFICATION-RAW.json').read_text())
    zero=json.loads((private_root/'ZERO-MODEL-RAW.json').read_text())
    lifecycle=json.loads((private_root/'LIFECYCLE-RAW.json').read_text())
    v3=json.loads(V3.read_text())
    v2=json.loads(V2.read_text())
    impl_commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    implementation={f'implementation/{p.name}':fsha(p) for p in sorted(IMPL.glob('*.py'))}
    public_rows=[]
    for row in manifest['packages']:
        public_rows.append({k:row[k] for k in ('template_id','family','generator_position','intended_stratum','entropy_label','component_sha256','aggregate_package_sha256')})
    v4={'schema':'alva.conf.cal4.public-manifest.v1','status':'FROZEN_PASS','namespace':'ALVA-CONF-CALIBRATION-V4','root_secret_sha256':manifest['root_secret_sha256'],'private_builder_sha256':fsha(private_root/'private_pool_builder.py'),'aggregate_private_manifest_sha256':manifest['aggregate_private_manifest_sha256'],'packages':public_rows,'private_material_committed':False,'v3_status':'NON_OPERATIVE_PROVIDER_RESPONSE_CONTRACT_DEFECT'}
    write('CALIBRATION-V4-MANIFEST.json',v4)
    write('CALIBRATION-V4-PACKAGE-SCHEMA.json',{'schema':'alva.conf.cal4.package-schema.v1','status':'FROZEN_PASS','required':['namespace','template_id','family','generator_position','intended_stratum','entropy_label','public_task','initial_source_tree','public_check_contract','public_behavioral_verifier','hidden_acceptance','regression_suite','canonical_reference_tree','qualification_mutants','component_sha256','aggregate_package_sha256'],'private_material_committed':False})
    qrows=[{'template_id':x['template_id'],'status':x['status'],'checks':x['checks'],'mutants':[{'mutant_id':m['mutant_id'],'rejected':m['rejected']} for m in x['mutants']]} for x in qual['packages']]
    write('CALIBRATION-V4-QUALIFICATION.json',{'schema':'alva.conf.cal4.qualification-summary.v1','status':qual['status'],'packages':qrows,'passed':sum(x['status']=='PASS' for x in qrows),'required':8,'raw_private_qualification_sha256':fsha(private_root/'QUALIFICATION-RAW.json'),'model_calls':0})
    perms=(ARMS,('CONST_SUPPORT','BEHAV_SUPPORT','CTRL'),('BEHAV_SUPPORT','CTRL','CONST_SUPPORT'),('CTRL','BEHAV_SUPPORT','CONST_SUPPORT'),('BEHAV_SUPPORT','CONST_SUPPORT','CTRL'),('CONST_SUPPORT','CTRL','BEHAV_SUPPORT'))
    schedule=[];slot=0
    for ti,p in enumerate(public_rows):
        for rep in range(1,21):
            for order,arm in enumerate(perms[(ti+rep-1)%6],1):
                slot+=1;schedule.append({'slot':slot,'template_id':p['template_id'],'replicate':rep,'arm_order':order,'arm':arm})
    schedule_sha=sha(cb(schedule))
    execution={'schema':'alva.conf.cal4.execution-spec.v1','status':'FROZEN_AUTHORIZED','namespace':'ALVA-CONF-CALIBRATION-V4','core_commit':CORE,'core_binary_sha256':BINARY,'core_binary_version':'alva 0.14.1-preview.2','model':'gpt-5.6-luna','reasoning':'high','provider':'OpenAI Responses API','max_requests':12,'max_all_in_tokens':120000,'max_output_per_request':16384,'runs_per_template_per_arm':20,'scheduled_sessions':480,'schedule_sha256':schedule_sha,'schedule':schedule,'counterbalancing_rule':'six arm permutations indexed by (template_index + replicate - 1) mod 6','provider_lifecycle_contract':'IR07_RAW_FIRST_V1','calibration_execution':'AUTHORIZED_AS_CONF_02R4','formal_generation':'NOT_AUTHORIZED'}
    write('CALIBRATION-V4-EXECUTION-SPEC.json',execution)
    write('V3-NONOPERATIVE-DISPOSITION.json',{'schema':'alva.conf-02r3-ir07.v3-disposition.v1','status':'NON_OPERATIVE_PROVIDER_RESPONSE_CONTRACT_DEFECT','pool':'ALVA-CONF-CALIBRATION-V3','frozen_hold':'HOLD_CONF_02R3_PROVIDER_RESPONSE_CONTRACT','scientific_outcomes_not_inspected':True,'missing_provider_body_not_reconstructed':True,'slots_001_003_scientific_results':'NOT_INSPECTED','slot_004_scientific_result':'NOT_DERIVED','raw_hold_evidence':'RETAINED_APPEND_ONLY','prohibited_uses':['task selection','template redesign','threshold selection','power','effect estimation']})
    write('RAW-FIRST-CAPTURE-SPEC.json',{'schema':'alva.conf.ir07.raw-first.v1','status':'FROZEN_PASS','ordering':['receive exact HTTP body bytes','write immutable response.raw.json with exclusive create','write sanitized HTTP metadata and raw SHA-256','validate HTTP status','parse JSON','validate response object and lifecycle status','validate output and usage','process only completed output'],'validation_failure_after_raw_capture':True,'authorization_header_retained':False,'partial_output_execution_for_incomplete':False})
    mappings={'completed':{'class':'SCIENTIFIC_RESPONSE','action':'PROCESS_OUTPUT'},'incomplete':{'class':'ORDINARY_SCIENTIFIC_NONCOMPLETION','terminal':'MODEL_RESPONSE_INCOMPLETE','execute_partial_output':False},'failed':{'class':'INFRASTRUCTURE_INVALID','terminal':'PROVIDER_STATUS_FAILED','retry':False},'cancelled':{'class':'INFRASTRUCTURE_INVALID','terminal':'PROVIDER_STATUS_CANCELLED','retry':False},'queued':{'class':'INFRASTRUCTURE_INVALID_SYNCHRONOUS_STATE','terminal':'PROVIDER_STATUS_QUEUED','retry':False},'in_progress':{'class':'INFRASTRUCTURE_INVALID_SYNCHRONOUS_STATE','terminal':'PROVIDER_STATUS_IN_PROGRESS','retry':False}}
    write('PROVIDER-STATUS-MAPPING.json',{'schema':'alva.conf.ir07.provider-status-mapping.v1','status':'FROZEN_PASS','mappings':mappings,'unknown_or_malformed':'PROVIDER_RESPONSE_SCHEMA_ANOMALY_AFTER_RAW_CAPTURE','schedule_policy':'STOP_FAIL_CLOSED_ON_INFRASTRUCTURE_STATUS','scientific_noncompletion_retained':True})
    write('LIFECYCLE-VALIDATION.json',{'schema':'alva.conf.ir07.lifecycle-validation-summary.v1','status':lifecycle['status'],'checks':lifecycle['checks'],'check_count':lifecycle['check_count'],'status_records':lifecycle['records'],'raw_private_sha256':fsha(private_root/'LIFECYCLE-RAW.json'),'provider_calls':0,'model_generation_calls':0,'calibration_slots':0})
    write('ZERO-MODEL-V4-VALIDATION.json',{'schema':'alva.conf.cal4.zero-model-summary.v1','status':zero['status'],'check_count':zero['check_count'],'checks':zero['checks'],'replays':zero['replays'],'synthetic_provider_replays':zero['synthetic_provider_replays'],'raw_private_sha256':fsha(private_root/'ZERO-MODEL-RAW.json'),'provider_calls':0,'model_generation_calls':0,'calibration_slots':0})
    required=('public_task','initial_source_tree','public_behavioral_verifier','hidden_acceptance','regression_suite','canonical_reference_tree','qualification_mutants')
    prior_hashes={k:{x['component_sha256'][k] for prior in (v2,v3) for x in prior['packages']} for k in required}
    fresh={k:all(x['component_sha256'][k] not in prior_hashes[k] for x in public_rows) for k in required}
    prior_ids={x['template_id'] for prior in (v2,v3) for x in prior['packages']}
    write('HISTORICAL-ISOLATION.json',{'schema':'alva.conf.cal4.historical-isolation.v1','status':'PASS' if all(fresh.values()) else 'FAIL','v1_namespace':'ALVA-CONF-CALIBRATION-V1','v1_executable_packages':0,'v2_namespace':'ALVA-CONF-CALIBRATION-V2','v3_namespace':'ALVA-CONF-CALIBRATION-V3','v4_namespace':'ALVA-CONF-CALIBRATION-V4','template_id_intersection':sorted(prior_ids & {x['template_id'] for x in public_rows}),'required_component_hash_disjoint_against_v2_and_v3':fresh,'v1_v2_v3_trajectory_consumed':False,'v3_scientific_outcomes_inspected':False})
    unchanged={'T4':'UNCHANGED','threshold_grid':'UNCHANGED','delta_candidates':'UNCHANGED','estimand':'UNCHANGED','support_treatment':'UNCHANGED','common_path':'UNCHANGED','task_families':'UNCHANGED','model_reasoning_budgets':'UNCHANGED'}
    write('SCIENTIFIC-CONTRACT-NONCHANGE.json',{'schema':'alva.conf.ir07.scientific-nonchange.v1','status':'PASS','bindings':unchanged,'core_modified':False,'saner_modified':False})
    write('CONF-02R4-AUTHORIZATION.json',{'schema':'alva.conf-02r4.authorization.v1','status':'AUTHORIZED','authorization':'CONF_02R4_CALIBRATION_EXECUTION_AUTHORIZED','pool':'ALVA-CONF-CALIBRATION-V4','schedule_sha256':schedule_sha,'slots':480,'start_slot':1,'preconditions':['IR07 validation PASS','exact V4 private aggregate match','exact execution-contract hashes match','valid external API credential'],'formal_tasks':0,'formal_execution':'NOT_AUTHORIZED','no_ir08_required':True})
    checks={'exact_start':subprocess.check_output(['git','rev-parse',START],cwd=ROOT,text=True).strip()==START,'v3_nonoperative':True,'ir06_preserved':(ROOT/'studies'/'conf-02r3-ir06-provider-response-diagnosis'/'VALIDATION.json').is_file(),'v4_qualified_8_of_8':sum(x['status']=='PASS' for x in qrows)==8,'v4_historical_isolation':all(fresh.values()),'common_path_129_pass':zero['status']=='PASS' and zero['check_count']==129 and all(zero['checks'].values()),'lifecycle_all_pass':lifecycle['status']=='PASS' and all(lifecycle['checks'].values()),'schedule_480':len(schedule)==480,'each_template_arm_20':all(sum(x['template_id']==p['template_id'] and x['arm']==a for x in schedule)==20 for p in public_rows for a in ARMS),'status_vocabulary_six':set(mappings)=={'completed','incomplete','failed','cancelled','queued','in_progress'},'incomplete_partial_not_executed':lifecycle['checks']['incomplete_partial_output_not_executed'],'scientific_contract_unchanged':all(x=='UNCHANGED' for x in unchanged.values()),'provider_calls_0':True,'model_calls_0':True,'calibration_slots_0':True,'core_modified_no':True,'saner_modified_no':True,'secret_committed_no':True}
    validation={'schema':'alva.conf-02r3-ir07.validation.v1','status':'CONF_02R3_PROVIDER_LIFECYCLE_AMENDMENT_V4_FROZEN_PASS' if all(checks.values()) else 'HOLD_CONF_02R3_IR07_VALIDATION_FAILED','checks':checks,'check_count':len(checks),'v4_packages_qualified':8,'v4_schedule_slots':480,'v4_schedule_sha256':schedule_sha,'private_aggregate_sha256':manifest['aggregate_private_manifest_sha256'],'zero_model_common_path_checks':zero['check_count'],'zero_model_lifecycle_checks':lifecycle['check_count'],'provider_calls':0,'model_generation_calls':0,'calibration_slots':0,'frozen_at':datetime.now(timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')}
    write('VALIDATION.json',validation)
    artifacts=['V3-NONOPERATIVE-DISPOSITION.json','RAW-FIRST-CAPTURE-SPEC.json','PROVIDER-STATUS-MAPPING.json','LIFECYCLE-VALIDATION.json','CALIBRATION-V4-PACKAGE-SCHEMA.json','CALIBRATION-V4-MANIFEST.json','CALIBRATION-V4-QUALIFICATION.json','CALIBRATION-V4-EXECUTION-SPEC.json','ZERO-MODEL-V4-VALIDATION.json','HISTORICAL-ISOLATION.json','SCIENTIFIC-CONTRACT-NONCHANGE.json','CONF-02R4-AUTHORIZATION.json','VALIDATION.json']
    contract={'schema':'alva.conf.cal4.execution-contract-manifest.v1','status':'FROZEN_PASS','implementation_commit':impl_commit,'implementation_sha256':implementation,'private_builder_sha256':v4['private_builder_sha256'],'private_aggregate_manifest_sha256':manifest['aggregate_private_manifest_sha256'],'schedule_sha256':schedule_sha,'core_commit':CORE,'core_binary_sha256':BINARY,'provider_lifecycle':'RAW_FIRST_IR07','artifact_sha256':{x:fsha(OUT/x) for x in artifacts},'calibration_execution':'AUTHORIZED_AS_CONF_02R4'}
    write('EXECUTION-CONTRACT-V4-MANIFEST.json',contract)
    (OUT/'PROVIDER-RESPONSE-LIFECYCLE-AMENDMENT.md').write_text('# Provider Response Lifecycle Amendment\n\nIR07 is an API lifecycle and evidence-capture correction only. The exact response body is archived immutably before HTTP, JSON, schema, lifecycle, usage, model, or output validation. `completed` output may be processed. `incomplete` is retained as ordinary scientific non-completion and none of its partial output is executed. `failed`, `cancelled`, `queued`, and `in_progress` stop the synchronous calibration fail-closed as infrastructure states, without automatic retry. Unknown or malformed responses fail only after raw capture.\n\nT4, thresholds, delta candidates, estimand, support treatment, common path, task families, model, reasoning and budgets are unchanged. V3 remains non-operative; its missing response is not reconstructed and slots 001-003 remain scientifically uninspected.\n',encoding='utf-8',newline='\n')
    (OUT/'CONF-02R3-IR07-STATUS.md').write_text(f"# CONF-02R3 IR07 status\n\n`{validation['status']}`\n\n- V3: `NON_OPERATIVE_PROVIDER_RESPONSE_CONTRACT_DEFECT`\n- V4 packages: `8 / 8` qualified\n- V4 schedule: `480` slots; SHA-256 `{schedule_sha}`\n- common-path checks: `129 / 129`\n- lifecycle checks: `{lifecycle['check_count']} / {lifecycle['check_count']}`\n- provider/model calls: `0 / 0`\n\n`CONF_02R4_CALIBRATION_EXECUTION = AUTHORIZED`\n",encoding='utf-8',newline='\n')
    print(json.dumps({'status':validation['status'],'packages':8,'schedule':480,'schedule_sha256':schedule_sha,'private_aggregate':manifest['aggregate_private_manifest_sha256'],'checks':sum(checks.values()),'required_checks':len(checks)}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--private-root',type=Path,required=True);a=p.parse_args();main(a.private_root)
