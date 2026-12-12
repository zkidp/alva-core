"""Read-only validation of committed IR05 public freeze records."""
from __future__ import annotations
import hashlib,json,sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3];OUT=ROOT/'studies'/'conf-02r2-ir05-common-path-v3-freeze'
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def load(n):return json.loads((OUT/n).read_text())
def main():
 v=load('VALIDATION.json');c=load('EXECUTION-CONTRACT-V3-MANIFEST.json');m=load('CALIBRATION-V3-MANIFEST.json');q=load('CALIBRATION-V3-QUALIFICATION.json');e=load('CALIBRATION-V3-EXECUTION-SPEC.json');z=load('ZERO-MODEL-V3-VALIDATION.json');a=load('API-COMPATIBILITY-PROBES.json');h=load('HISTORICAL-ISOLATION.json');d=load('V2-NONOPERATIVE-DISPOSITION.json')
 checks={'terminal':v['status']=='CONF_02R2_COMMON_PATH_AMENDMENT_V3_FROZEN_PASS','all_validation_checks':all(v['checks'].values()),'package_manifest':m['status']=='FROZEN_PASS' and len(m['packages'])==8,'qualification':q['status']=='PASS' and q['passed']==q['required']==8,'schedule':e['status']=='FROZEN_NOT_AUTHORIZED' and len(e['schedule'])==480 and e['schedule_sha256']==v['v3_schedule_sha256'],'zero_model':z['status']=='PASS' and z['check_count']==len(z['checks']) and all(z['checks'].values()),'api':a['status']=='PASS' and len(a['probes'])==9 and all(x['valid_response_contract'] for x in a['probes']),'historical_isolation':h['status']=='PASS' and not h['template_id_intersection'],'v2_nonoperative':d['status']=='NON_OPERATIVE_COMMON_PATH_IMPLEMENTATION_DEFECT','artifact_hashes':all(sha(OUT/n)==x for n,x in c['artifact_sha256'].items()),'not_authorized':e['calibration_execution']=='NOT_AUTHORIZED' and c['calibration_execution']=='NOT_AUTHORIZED','zero_calls':v['provider_generation_requests']==v['calibration_slots']==0}
 print(json.dumps({'status':'PASS' if all(checks.values()) else 'FAIL','checks':checks,'passed':sum(checks.values()),'required':len(checks)},sort_keys=True));return 0 if all(checks.values()) else 2
if __name__=='__main__':raise SystemExit(main())
