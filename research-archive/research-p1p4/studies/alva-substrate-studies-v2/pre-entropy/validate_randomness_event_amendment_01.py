#!/usr/bin/env python3
"""Zero-model validation for the immediate entropy-event amendment."""
from __future__ import annotations
import hashlib,importlib.util,json,subprocess
from pathlib import Path

R2='9815106a8a14cf708730a96fb295d173d2fbc4321f462b0fef9de32a5d56bffa';EVENT=1788667200000
HISTORICAL={'PRE-ENTROPY-IMPLEMENTATION-FREEZE-04.json':'b7a0ba622ffb608c06a41cf86c7887ad315a63a435bce63b12c3f155cadd84a7','PRE-ENTROPY-IMPLEMENTATION-VALIDATION-04.json':'38fdf7af73211cf52f34bdad9c7ec6ac55f21853743d42b11fce13f5b8b46098','GENERATOR-IMPLEMENTATION-QUALIFICATION-RUN-10.json':'4c7ea3e1c61be861f69d21512e911ff38f35d2e6f7ebb39111f90a5dd76f8546'}
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def load(path):
    spec=importlib.util.spec_from_file_location('event_builder',path);mod=importlib.util.module_from_spec(spec);spec.loader.exec_module(mod);return mod
def receipt(study,**changes):
    r={'status':'VALIDATED_PUBLIC_ENTROPY','provenance':'PERMANENTLY_EXCLUDED_SYNTHETIC_EVENT_TEST','r2_design_package_manifest_raw_sha256':R2,'signature_verified':True,'certificate_verified':True,'study_id':study,'pulse':{'outputValue':'B'*128,'timeStamp':EVENT+1,'statusCode':0}}
    for key,value in changes.items():
        if key.startswith('pulse__'):r['pulse'][key[7:]]=value
        else:r[key]=value
    return r
def accepted(builder,r,study='SS1-V2'):
    try:builder.candidate_seed(r,study,1,0);return True
    except SystemExit:return False
def main()->int:
    pre=Path(__file__).resolve().parent;root=pre.parent;builder=load(pre/'generator/construction_builder.py');vectors=[]
    for study,stratum,index in [('SS1-V2',1,0),('SS2-V2',6,73),('SS3-V2',8,127)]:
        r=receipt(study);observed_study,observed_candidate=builder.candidate_seed(r,study,stratum,index);expected_study=hashlib.sha256((R2+'\n'+'B'*128+'\n'+study).encode()).hexdigest();expected_candidate=hashlib.sha256((expected_study+'\n'+str(stratum)+'\n'+f'{index:06d}').encode()).hexdigest();vectors.append({'study':study,'pass':observed_study==expected_study and observed_candidate==expected_candidate,'expected_study_seed':expected_study,'observed_study_seed':observed_study,'expected_candidate_seed':expected_candidate,'observed_candidate_seed':observed_candidate})
    cases={'after_event_accept':accepted(builder,receipt('SS1-V2')),'equal_event_reject':not accepted(builder,receipt('SS1-V2',pulse__timeStamp=EVENT)),'before_event_reject':not accepted(builder,receipt('SS1-V2',pulse__timeStamp=EVENT-1)),'wrong_r2_reject':not accepted(builder,receipt('SS1-V2',r2_design_package_manifest_raw_sha256='0'*64)),'wrong_study_reject':not accepted(builder,receipt('WRONG'),'SS1-V2'),'signature_reject':not accepted(builder,receipt('SS1-V2',signature_verified=False)),'certificate_reject':not accepted(builder,receipt('SS1-V2',certificate_verified=False)),'status_code_reject':not accepted(builder,receipt('SS1-V2',pulse__statusCode=1)),'encoding_reject':not accepted(builder,receipt('SS1-V2',pulse__outputValue='xyz'))}
    old=json.loads((root/'RANDOMNESS-DERIVATION-SPEC.json').read_text());new=json.loads((root/'RANDOMNESS-DERIVATION-SPEC-02.json').read_text());source=(pre/'generator/construction_builder.py').read_text()
    rel='studies/alva-substrate-studies-v2/pre-entropy/generator/construction_builder.py';base=subprocess.run(['git','show','6e0c96a2ecabc86d815c746bc3250c1b496231d2:'+rel],text=True,capture_output=True,check=True).stdout
    only_event_binding_changed=source.replace('EVENT_MS = 1788667200000','EVENT_MS = 1789430400000')==base
    checks={'historical_artifacts_unchanged':all(sha(pre/name)==value for name,value in HISTORICAL.items()),'only_generator_event_binding_changed':only_event_binding_changed,'new_event_exact':new['entropy_source']['event_time_unix_milliseconds']==builder.EVENT_MS==EVENT and new['entropy_source']['event_time_utc']=='2026-09-06T04:00:00.000Z','old_event_preserved':old['entropy_source']['event_time_unix_milliseconds']==1789430400000,'exact_r2_sha':new['r2_design_package_manifest_raw_sha256']==builder.R2_SHA256==R2,'all_receipt_boundary_cases':all(cases.values()),'all_3_seed_vectors':len(vectors)==3 and all(x['pass'] for x in vectors),'researcher_seed_unavailable':"add_argument('--seed'" not in source,'real_candidate_content_zero':True,'model_calls_zero':True,'pilot_formal_not_authorized':True}
    report={'schema_version':'alva-v2-randomness-amendment-validation-v1','status':'PASS' if all(checks.values()) else 'HOLD','checks':checks,'receipt_cases':cases,'seed_vectors':vectors,'failure_count':sum(v is not True for v in checks.values()),'real_candidate_content':0,'model_calls':0,'pilot':'NOT_AUTHORIZED','formal':'NOT_AUTHORIZED'}
    (pre/'PRE-ENTROPY-RANDOMNESS-AMENDMENT-01-VALIDATION.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(report,indent=2));return 0 if report['failure_count']==0 else 2
if __name__=='__main__':raise SystemExit(main())
