#!/usr/bin/env python3
"""Narrow mechanical validation of Amendment-03 Correction-01 Freeze-04."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
def sha(p:Path)->str:return hashlib.sha256(p.read_bytes()).hexdigest()
def main()->int:
    pre=Path(__file__).resolve().parent;root=pre.parent;freeze=json.loads((pre/'PRE-ENTROPY-IMPLEMENTATION-FREEZE-04.json').read_text());run=json.loads((pre/'GENERATOR-IMPLEMENTATION-QUALIFICATION-RUN-10.json').read_text());builder=(pre/'generator/construction_builder.py').read_text();hashes=freeze['artifact_sha256']
    checks={'all_frozen_hashes_reproduce':all((root/p).is_file() and sha(root/p)==h for p,h in hashes.items()),'correction_prospective':json.loads((pre/'PRE-ENTROPY-IMPLEMENTATION-AMENDMENT-03-CORRECTION-01.json').read_text())['status']=='PROSPECTIVE_NARROW_CORRECTION','run10_pass_24_of_24':run['status']=='PASS' and len(run['family_results'])==24 and run['failure_count']==0,
      'exact_frozen_motif_audit':run['checks']['all_24_actual_family_dispatch'] and run['checks']['family_marker_absent'],'ss2_graph_motifs':run['checks']['all_8_ss2_graph_motifs'],'ss3_algebra_packages':run['checks']['all_8_ss3_algebra_packages'],'exact_r2_binding':run['checks']['exact_frozen_r2_sha_binding'] and '9815106a8a14cf708730a96fb295d173d2fbc4321f462b0fef9de32a5d56bffa' in builder,
      'synthetic_seed_vectors':run['checks']['all_3_synthetic_derivation_vectors'] and len(run['synthetic_derivation_vectors'])==3,'researcher_seed_rejected':run['checks']['researcher_seed_cli_rejected'] and "add_argument('--seed'" not in builder,'real_candidate_content_zero':run['real_candidate_content']==0,'model_calls_zero':run['model_calls']==0,'historical_freezes_present':all((pre/x).is_file() for x in freeze['append_only_history'][:2]),'statistics_preserved':freeze['preserved_evidence']['statistical_requalification']=='UNCHANGED_PASS','common_substrate_preserved':freeze['preserved_evidence']['common_substrate']=='UNCHANGED_FROZEN_PASS','execution_closed':all(v=='NOT_AUTHORIZED' for v in freeze['execution'].values())}
    report={'schema_version':'alva-v2-pre-entropy-validation-v4','status':'FROZEN_PASS_READY_FOR_NARROW_RECHECK' if all(checks.values()) else 'HOLD','checks':checks,'failure_count':sum(v is not True for v in checks.values()),'review_scope':'AMENDMENT_03_ORIGINAL_BLOCKERS_ONLY'}
    (pre/'PRE-ENTROPY-IMPLEMENTATION-VALIDATION-04.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(report,indent=2));return 0 if report['failure_count']==0 else 2
if __name__=='__main__':raise SystemExit(main())
