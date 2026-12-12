"""Freeze sanitized IR08 evidence; never reads any calibration trajectory."""
import argparse
import collections
import json
import subprocess
from datetime import datetime,timezone
from pathlib import Path
from contract_engine import canonical,sha

ROOT=Path(__file__).resolve().parents[3]
OUT=ROOT/'studies/conf-02r4-ir08-prompt-policy-v5-freeze'
OLD=ROOT/'studies/conf-02r3-ir07-provider-lifecycle-v4-freeze'
START='5ad7dc426e9b599817c322a21af83d11385fa8bf'
CORE='c4bcfb8c092a2e54736b7d7955a63e5dc2d72566'
BINARY='d21a8fb384067bdb6285fd8fefc6a1e4e5eab9f9deccf84aff4ff03cbc68c4ad'
ARMS=('CTRL','CONST_SUPPORT','BEHAV_SUPPORT')
PERMS=(ARMS,('CONST_SUPPORT','BEHAV_SUPPORT','CTRL'),('BEHAV_SUPPORT','CTRL','CONST_SUPPORT'),
       ('CTRL','BEHAV_SUPPORT','CONST_SUPPORT'),('BEHAV_SUPPORT','CONST_SUPPORT','CTRL'),('CONST_SUPPORT','CTRL','BEHAV_SUPPORT'))
UNCHANGED=('contract_engine.py','hidden_scorer.py','lifecycle_validate.py','provider_contract.py','qualify_pool.py',
           'support_runtime.py','token_admission.py','tool_dispatcher.py','zero_model_validate.py')

def load(p):return json.loads(p.read_bytes())
def digest(p):return sha(p.read_bytes())
def git(*args):return subprocess.check_output(['git',*args],cwd=ROOT).decode().strip()
def write(name,value):
    with (OUT/name).open('xb') as f:f.write(canonical(value)+b'\n')
def text(name,value):
    with (OUT/name).open('x',encoding='utf-8',newline='\n') as f:f.write(value)

def freeze(evidence):
    e=load(evidence);old=load(OLD/'EXECUTION-CONTRACT-V4-MANIFEST.json')
    oldspec=load(OLD/'CALIBRATION-V4-EXECUTION-SPEC.json')
    assert e['status']=='PASS' and all(e['checks'].values())
    assert not git('status','--porcelain'), 'COMMIT_IMPLEMENTATION_BEFORE_FREEZE'
    implementation_commit=git('rev-parse','HEAD')
    assert subprocess.call(['git','merge-base','--is-ancestor',START,implementation_commit],cwd=ROOT)==0
    implementation={f'implementation/{f.name}':digest(f) for f in sorted((OUT/'implementation').glob('*.py'))}
    assert all(implementation[k]==v for k,v in e['implementation_sha256'].items()),'SERVER_SOURCE_MISMATCH'
    unchanged={n:implementation['implementation/'+n]==old['implementation_sha256']['implementation/'+n] for n in UNCHANGED}
    assert all(unchanged.values()),unchanged
    # Bind scientific design as bytes, without rerunning statistics or reading
    # scientific outcomes. All references are normative/prospective documents.
    scientific_files=list((ROOT/'studies/conf-00-unified-bottleneck-alignment').glob('*.md'))
    scientific_files += [ROOT/'studies/conf-01-calibration-readiness'/n for n in (
        'CALIBRATION-GENERATION-SPEC.json','CALIBRATION-EXECUTION-SPEC.json','POWER-ENGINE-SPEC.json',
        'EXACT-INTERACTION-TEST-SPEC.md','implementation/exact_interaction_test.py','implementation/power_engine.py','implementation/independent_exact_bound.py')]
    scientific={str(p.relative_to(ROOT)).replace('\\','/'):digest(p) for p in scientific_files}
    rows=e['manifest']['packages'];aggregate=e['manifest']['aggregate_private_manifest_sha256']
    schedule=[]
    for ti,row in enumerate(rows):
        for rep in range(1,21):
            for order,arm in enumerate(PERMS[(ti+rep-1)%6],1):
                schedule.append({'slot':len(schedule)+1,'template_id':row['template_id'],'replicate':rep,'arm_order':order,'arm':arm})
    schedule_sha=sha(canonical(schedule))
    counts=collections.Counter((r['template_id'],r['arm']) for r in schedule)
    def schedule_shape(s):return [{k:v for k,v in r.items() if k!='template_id'} for r in s]
    assert schedule_shape(schedule)==schedule_shape(oldspec['schedule'])
    q=e['qualification'];z=e['common_path'];l=e['lifecycle'];p=e['prompt_policy']
    allchecks={**{'common:'+k:v for k,v in z['checks'].items()},**{'lifecycle:'+k:v for k,v in l['checks'].items()},
               **{'policy:'+k:v for k,v in p['checks'].items()},**{'schedule:'+k:v for k,v in p['scheduler_checks'].items()},
               **{x['template_id']+':'+k:v for x in q['packages'] for k,v in x['checks'].items()}}
    assert all(allchecks.values())
    prior=[load(ROOT/n) for n in (
      'studies/conf-01b-fresh-executable-calibration-pool/CALIBRATION-V2-MANIFEST.json',
      'studies/conf-02r2-ir05-common-path-v3-freeze/CALIBRATION-V3-MANIFEST.json',
      'studies/conf-02r3-ir07-provider-lifecycle-v4-freeze/CALIBRATION-V4-MANIFEST.json')]
    required=('public_task','initial_source_tree','public_behavioral_verifier','hidden_acceptance','regression_suite','canonical_reference_tree','qualification_mutants')
    disjoint={k:all(r['component_sha256'][k] not in {x['component_sha256'][k] for v in prior for x in v['packages']} for r in rows) for k in required}
    id_intersection=sorted({r['template_id'] for r in rows}&{x['template_id'] for v in prior for x in v['packages']})
    entropy_intersection=sorted({r['entropy_label'] for r in rows}&{x['entropy_label'] for v in prior for x in v['packages']})
    assert all(disjoint.values()) and not id_intersection and not entropy_intersection
    assert [r['family'] for r in rows]==[r['family'] for r in prior[-1]['packages']]
    write('V4-NONOPERATIVE-DISPOSITION.json',{
       'pool':'ALVA-CONF-CALIBRATION-V4','status':'NON_OPERATIVE_PROVIDER_PROMPT_POLICY_DISPOSITION_UNDERSPECIFIED',
       'retained_hold':'HOLD_CONF_02R4_PROVIDER_HTTP_400','evidence_commit':START,
       'reason':'The V4 HTTP infrastructure rule did not prospectively distinguish content-dependent provider policy rejection; post-randomization exclusion could cause post-treatment selection.',
       'prior_evidence':'PRESERVED_APPEND_ONLY','remaining_478_slots':'NOT_RESUMED','existing_rejection':'NOT_RECODED',
       'scientific_results_inspected':0,'scientific_results_used':0,'slot001_result_inspected':False,'slot002_trajectory_inspected':False,
       'support_delivery_determined':False,'prompt_text_inspected_or_tuned':False})
    write('PROMPT-POLICY-DISPOSITION-SPEC.json',{
       'status':'FROZEN','ordering':['IMMUTABLE_RAW_HTTP_BODY','SANITIZED_HTTP_METADATA','PARSE_PROVIDER_ERROR','MATCH_EXACT_PREDICATE','SLOT_LOCAL_TERMINAL'],
       'scope':'GENERATION_RESPONSE_AFTER_RAW_FIRST_CAPTURE','predicate':{'http_status':400,'error.type':'invalid_request_error','error.code':'invalid_prompt','matching':'EXACT_CONJUNCTION'},
       'provider_disposition':'PROMPT_POLICY_REJECTED','scientific_class':'ORDINARY_SCIENTIFIC_NONCOMPLETION',
       'terminal':'PROVIDER_PROMPT_REJECTED','classification':'OTHER_OPEN','audit_subtype':'PROVIDER_PROMPT_REJECTED',
       'retry':False,'replacement':False,'execute_provider_output':False,'further_request_this_slot':False,
       'generation_attempt_counted':True,'correctness':0,'denominator_included':True,
       'usage_absent_or_inconsistent':{'flag':'PROVIDER_COST_TELEMETRY_MISSING','exact_provider_total_tokens':None,'known_previous_usage':'SUBTOTAL_ONLY','invent_zero':False},
       'other_http_errors':'INHERITED_INFRASTRUCTURE_GLOBAL_HOLD','input_token_counter':'UNCHANGED',
       'other_lifecycle_states':'IR07_UNCHANGED','incomplete_terminal':'MODEL_RESPONSE_INCOMPLETE','incomplete_reason':'SEPARATE_LIFECYCLE_METADATA',
       'policy_configuration_change':False,'policy_evasion_or_phrase_probing':False,
       'provider_contract_reference':'https://developers.openai.com/api/reference/python/resources/responses/methods/retrieve',
       'mapping_authority':'PROTOCOL_OWNER_IR08; not represented as provider-mandated scientific classification'})
    write('SCIENTIFIC-NONCOMPLETION-PRECEDENCE.json',{
       'status':'FROZEN','first_rule':'terminal == PROVIDER_PROMPT_REJECTED -> end_to_end_correct = false, classification = OTHER_OPEN',
       'audit_subtype':'PROVIDER_PROMPT_REJECTED','post_terminal_diagnostic_rescue':False,
       'post_terminal_audit_scoring':'UNCHANGED_ALLOWED','precedence_before':['END_TO_END_CORRECT','CONSTRUCTION_OPEN','BEHAVIORAL_OPEN'],
       'diagnostic_state_combinations_tested':16,'real_runner_all_diagnostics_pass_test':p['checks']['correctness_override_despite_all_pass'],
       'denominator_included':True,'ctrl_bottleneck_purity':'OTHER_OPEN participates; never silently dropped'})
    write('PROMPT-POLICY-FIXTURE-VALIDATION.json',{
       'status':p['status'],'checks':p['checks'],'check_count':p['check_count'],'fixture_binding':e['fixture_binding'],
       'raw_evidence_sha256':e['private_raw_hashes']['private-qualified/PROMPT-POLICY-RAW.json'],
       'fixture_transport':'OFFLINE_PROVIDER_POST_OVERRIDE_NETWORK_SOCKET_BLOCKED','provider_calls':0,'model_generation_calls':0,
       'scientific_fixture_use':'V5 mechanically scripted, permanently excluded; not a calibration observation'})
    write('SCHEDULER-CANDIDATE-LOCAL-VALIDATION.json',{
       'status':p['status'],'checks':p['scheduler_checks'],'check_count':p['scheduler_check_count'],
       'execution_path':'run_calibration.execute_schedule -> execute_slot -> Provider.generate -> Slot.finish',
       'real_provider_calls':0,'calibration_slots':0,'replacement_or_retry':False})
    write('CALIBRATION-V5-MANIFEST.json',{
       'schema':'alva.conf.cal5.public-manifest.v1','status':'FROZEN_PASS','namespace':'ALVA-CONF-CALIBRATION-V5',
       'packages':rows,'package_count':8,'aggregate_private_manifest_sha256':aggregate,
       'root_secret_sha256':e['manifest']['root_secret_sha256'],'private_builder_sha256':e['private_builder_sha256'],
       'private_correction_sha256':e['private_correction_sha256'],'private_material_committed':False})
    write('CALIBRATION-V5-QUALIFICATION.json',{
       'status':q['status'],'passed':sum(r['status']=='PASS' for r in q['packages']),'required':8,'packages':q['packages'],
       'checks':sum(len(r['checks']) for r in q['packages']),'raw_sha256':e['private_raw_hashes']['private-qualified/QUALIFICATION-RAW.json'],
       'mechanical_not_model_calibration':True,'model_calls':0})
    execution={k:v for k,v in oldspec.items() if k not in ('schema','namespace','schedule_sha256','schedule','calibration_execution')}
    execution.update({'schema':'alva.conf.cal5.execution-spec.v1','namespace':'ALVA-CONF-CALIBRATION-V5',
       'schedule_sha256':schedule_sha,'schedule':schedule,'calibration_execution':'AUTHORIZED_AS_CONF_02R5',
       'prompt_policy_contract':'PROMPT-POLICY-DISPOSITION-SPEC.json','scientific_precedence':'SCIENTIFIC-NONCOMPLETION-PRECEDENCE.json',
       'wall_time_seconds_per_session':1800,'no_retry_replacement_on_prompt_rejection':True,
       'start_slot':1,'runner_authorization_token':'CALIBRATION_EXECUTION_AUTHORIZED_V5'})
    write('CALIBRATION-V5-EXECUTION-SPEC.json',execution)
    write('ZERO-MODEL-V5-VALIDATION.json',{
       'status':'PASS','common_path':z,'lifecycle':l,'prompt_policy_checks':p['check_count'],
       'scheduler_checks':p['scheduler_check_count'],'package_checks':sum(len(r['checks']) for r in q['packages']),
       'total_checks':len(allchecks),'passed':sum(allchecks.values()),'provider_calls':0,'input_token_calls':0,
       'model_generation_calls':0,'calibration_slots':0,'private_raw_hashes':e['private_raw_hashes'],
       'development_authorship':'CURRENT_CODEX_SESSION; not claimed as zero-model authorship'})
    write('HISTORICAL-ISOLATION.json',{
       'status':'PASS','namespace':'ALVA-CONF-CALIBRATION-V5','prior_namespaces':['ALVA-CONF-CALIBRATION-V1','ALVA-CONF-CALIBRATION-V2','ALVA-CONF-CALIBRATION-V3','ALVA-CONF-CALIBRATION-V4'],
       'v1_executable_packages':0,'v1_boundary':'declarative V1 namespace/IDs not reused; no executable V1 package to hash-compare',
       'component_hash_disjoint_v2_v3_v4':disjoint,'template_id_intersection':id_intersection,'entropy_label_intersection':entropy_intersection,
       'freshness_method':'new single random root, new namespaced instances; entropy materializes constants/inputs/module identities; not label-only rehash',
       'historical_task_or_trajectory_generation_inputs':False,'v4_scientific_results_inspected':0,
       'only_v4_raw_member_read':e['fixture_binding']['member'],'raw_member_use':'PROVIDER_CONTRACT_FIXTURE_ONLY',
       'seed_redraws':0,'scope_note':'same prospective families; hash disjointness is byte identity evidence, not a claim of new task families or independent human authorship'})
    write('V5-BUILDER-CORRECTION-LEDGER.json',{
       'status':'PRE_FREEZE_MECHANICAL_CORRECTION_CLOSED','evidence':e['correction'],
       'first_qualification':'8/8 reference pass; 0/8 overall qualification due to unmaterialized wrong variants',
       'first_raw_retained':True,'operative_private_directory':'/srv/alva/execution/conf-02r4-ir08-v5/private-qualified',
       'correction':'indentation-aware materialization of the already-intended hidden-case and regression wrong functions',
       'task_initial_reference_public_hidden_regression_bytes':'UNCHANGED','thresholds':'UNCHANGED','root_and_candidate_seeds':'UNCHANGED',
       'scientific_outcomes_used':0,'replacement_seed_or_preferred_candidate_selection':False})
    write('SCIENTIFIC-CONTRACT-NONCHANGE.json',{
       'status':'PASS','inherited_runtime_exact_hash_checks':unchanged,'scientific_file_sha256':scientific,
       'same_template_family_order':True,'same_schedule_arm_replicate_order':True,
       't4':'THEORY_CANDIDATE_UNCHANGED','threshold_grid':'UNCHANGED','delta_candidates':'UNCHANGED','estimand':'UNCHANGED',
       'support_common_path_model_reasoning_budget':'UNCHANGED','exact_test_power_plan':'UNCHANGED',
       'core_modified':False,'saner_modified':False})
    write('EXECUTION-ENVIRONMENT.json',{
       'status':'BOUND','actual':e['environment'],'core_commit':CORE,'core_binary_path':'/srv/alva/evidence/ss2-execution-prep/g1/bin/alva',
       'runtime_requirements':'same frozen Linux core bytes; Python 3.10.12; standard library; no external model SDK',
       'secret_provisioning':'EXTERNAL_ONLY_FOR_FUTURE_EXECUTION; no credential read or provided in IR08'})
    write('PRIVATE-EVIDENCE-BINDING.json',{
       'status':'FROZEN','archive':e['private_archive'],'collected_public_evidence_sha256':digest(evidence),
       'private_source_paths':{'generated':'/srv/alva/execution/conf-02r4-ir08-v5/private','operative':'/srv/alva/execution/conf-02r4-ir08-v5/private-qualified'},
       'artifact_and_manifest_checks':e['checks'],'private_or_heldout_content_committed':False})
    checks={'ancestry_verified':True,'server_implementation_hashes_match':True,'inherited_9_files_raw_identical':all(unchanged.values()),
      'eight_fresh_packages_qualified':len(rows)==8 and all(r['status']=='PASS' for r in q['packages']),
      'all_offline_checks':all(allchecks.values()),'exact_predicate':p['checks']['exact_rejection_recognized'],
      'raw_first':p['checks']['raw_first_precedes_parser'],'correctness_override':p['checks']['correctness_override_despite_all_pass'],
      'denominator':p['checks']['denominator_retained'],'other_open':p['checks']['classification_other_open'],
      'missing_usage_not_zero':p['checks']['unknown_exact_run_cost_not_zero'],
      'next_slot_continues':p['scheduler_checks']['next_frozen_slot_closes'],
      'other_http_global_hold':all(v for k,v in p['scheduler_checks'].items() if k.endswith('_global_hold')),
      'lifecycle_unmodified_tests':all(l['checks'].values()),'fresh_bytes':all(disjoint.values()),
      'schedule_480':len(schedule)==480,'eight_by_three_by_twenty':len(counts)==24 and set(counts.values())=={20},
      'counterbalance_unchanged':schedule_shape(schedule)==schedule_shape(oldspec['schedule']),
      'private_integrity':all(e['checks'].values()),'canonical_core':e['environment']['core_binary_sha256']==BINARY,
      'prior_holds_append_only':all(line.startswith('A\tstudies/conf-02r4-ir08-prompt-policy-v5-freeze/') for line in git('diff','--name-status',START,'HEAD').splitlines()),
      'provider_calls_zero':e['provider_calls']==e['input_token_calls']==e['model_generation_calls']==0,
      'calibration_slots_zero':e['calibration_slots']==0,'v4_results_not_inspected':True,'core_saner_not_modified':True}
    assert all(checks.values()),checks
    write('VALIDATION.json',{'status':'CONF_02R4_PROMPT_POLICY_DISPOSITION_V5_FROZEN_PASS','checks':checks,'check_count':len(checks),
       'failure_count':0,'total_zero_model_checks':len(allchecks),'v5_packages_qualified':8,'schedule_slots':480,
       'schedule_sha256':schedule_sha,'private_aggregate_sha256':aggregate,'provider_calls':0,'input_token_calls':0,'model_generation_calls':0,
       'calibration_slots':0,'scientific_outcomes_inspected':0,'frozen_at':datetime.now(timezone.utc).isoformat()})
    write('REAUTHORIZATION.json',{'status':'AUTHORIZED','node':'CONF-02R5','authorization':'AUTHORIZED_NEW_COMPLETE_EXECUTION_ATTEMPT',
       'runner_authorization_token':'CALIBRATION_EXECUTION_AUTHORIZED_V5','start_slot':1,'slots':480,'pool':'ALVA-CONF-CALIBRATION-V5',
       'private_aggregate_sha256':aggregate,'schedule_sha256':schedule_sha,'execution_spec_sha256':digest(OUT/'CALIBRATION-V5-EXECUTION-SPEC.json'),
       'preconditions':['IR08 frozen artifacts and raw hashes verify','exact V5 package hashes verify','canonical binary/environment verify','valid external credential'],
       'not_executed_in_ir08':True,'formal_tasks':0,'formal_execution':'NOT_AUTHORIZED'})
    text('CONF-02R4-IR08-STATUS.md',f'''# CONF-02R4 IR08

`CONF_02R4_PROMPT_POLICY_DISPOSITION_V5_FROZEN_PASS`

V4: `NON_OPERATIVE_PROVIDER_PROMPT_POLICY_DISPOSITION_UNDERSPECIFIED`. All earlier HOLDs retained; no V4 scientific result, trajectory, prompt or support-delivery inspection. Only the retained exact HTTP error was used offline.

V5: 8/8 packages qualified; 480 fresh schedule slots. Private aggregate `{aggregate}`; canonical schedule SHA-256 `{schedule_sha}`.

Offline qualification: {z['check_count']} common-path + {l['check_count']} lifecycle + {p['check_count']} prompt-policy + {p['scheduler_check_count']} scheduler + 48 package checks = {len(allchecks)}/{len(allchecks)}. Current Codex performed development; these counts do not imply human-only authorship.

The first pre-freeze package qualification failed because wrong-variant replacement omitted module indentation. Its evidence is retained. The additive correction changed only mutant materialization, with all task/initial/reference/oracle bytes and seeds preserved. No scientific result or policy-trigger text informed this correction.

Provider/input-token/model calls = 0; calibration slots = 0. No Core or SANER modification; no API secret read or committed. Private task/reference/evidence bytes remain outside the research Git repository.

`CONF-02R5 = AUTHORIZED_NEW_COMPLETE_EXECUTION_ATTEMPT`, from V5 slot 001 only after the exact freeze preconditions verify. **Not executed in IR08. STOP.**
''')
    artifacts={f.name:digest(f) for f in OUT.iterdir() if f.is_file() and f.suffix in ('.json','.md')}
    contract={'schema':'alva.conf.cal5.execution-contract-manifest.v1','status':'FROZEN_PASS','evidence_start':START,
       'implementation_commit':implementation_commit,'implementation_sha256':implementation,'artifact_sha256':artifacts,
       'private_aggregate_manifest_sha256':aggregate,'schedule_sha256':schedule_sha,'core_commit':CORE,'core_binary_sha256':BINARY,
       'private_builder_sha256':e['private_builder_sha256'],'private_correction_sha256':e['private_correction_sha256'],
       'provider_lifecycle':'IR07_RAW_FIRST_PLUS_IR08_EXACT_PROMPT_POLICY','calibration_execution':'AUTHORIZED_AS_CONF_02R5',
       'external_manifest_no_self_hash':True}
    write('EXECUTION-CONTRACT-V5-MANIFEST.json',contract)
    print(json.dumps({'status':'PASS','checks':len(allchecks),'packages':8,'slots':480,'aggregate':aggregate,'schedule_sha256':schedule_sha}))

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--evidence',type=Path,required=True);a=p.parse_args();freeze(a.evidence)
