#!/usr/bin/env python3
"""Narrow mechanical validation of the Amendment-03 additive freeze."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def main()->int:
    pre=Path(__file__).resolve().parent;root=pre.parent;freeze=json.loads((pre/'PRE-ENTROPY-IMPLEMENTATION-FREEZE-03.json').read_text());run=json.loads((pre/'GENERATOR-IMPLEMENTATION-QUALIFICATION-RUN-07.json').read_text());builder=(pre/'generator/construction_builder.py').read_text()
    hashes=freeze['artifact_sha256'];checks={'all_frozen_hashes_reproduce':all((root/p).is_file() and sha(root/p)==h for p,h in hashes.items()),'amendment03_prospective':json.loads((pre/'PRE-ENTROPY-IMPLEMENTATION-AMENDMENT-03.json').read_text())['status']=='PROSPECTIVE_AUTHORIZATION',
      'run07_pass_24_of_24':run['status']=='PASS' and len(run['family_results'])==24 and run['failure_count']==0,'actual_family_dispatch':run['checks']['all_24_actual_family_dispatch'] and run['checks']['family_marker_absent'],'ss2_graph_motifs':run['checks']['all_8_ss2_graph_motifs'],'ss3_algebra_packages':run['checks']['all_8_ss3_algebra_packages'],
      'candidate_seed_internal':'def candidate_seed(' in builder and "add_argument('--seed'" not in builder and 'R2_SHA256' in builder,'researcher_seed_cli_rejected':run['checks']['researcher_seed_cli_rejected'],'real_candidate_content_zero':run['real_candidate_content']==0,'model_calls_zero':run['model_calls']==0,
      'statistics_preserved':freeze['preserved_evidence']['statistical_requalification']=='UNCHANGED_PASS','common_substrate_preserved':freeze['preserved_evidence']['common_substrate']=='UNCHANGED_FROZEN_PASS','execution_closed':all(v=='NOT_AUTHORIZED' for v in freeze['execution'].values())}
    report={'schema_version':'alva-v2-pre-entropy-validation-v3','status':'FROZEN_PASS_READY_FOR_NARROW_REVIEW' if all(checks.values()) else 'HOLD','checks':checks,'failure_count':sum(v is not True for v in checks.values()),'review_scope':'AMENDMENT_03_ONLY'}
    (pre/'PRE-ENTROPY-IMPLEMENTATION-VALIDATION-03.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(report,indent=2));return 0 if report['failure_count']==0 else 2
if __name__=='__main__':raise SystemExit(main())
