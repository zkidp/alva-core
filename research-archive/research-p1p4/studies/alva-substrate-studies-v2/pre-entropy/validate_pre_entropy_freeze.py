#!/usr/bin/env python3
"""Mechanical validation for the V2 pre-entropy implementation package."""
from __future__ import annotations
import argparse,ast,hashlib,json
from collections import Counter
from pathlib import Path

def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def imports(path):
    out=[]
    for node in ast.walk(ast.parse(path.read_text(encoding='utf-8'))):
        if isinstance(node,ast.Import):out.extend(x.name for x in node.names)
        elif isinstance(node,ast.ImportFrom):out.append(node.module or '')
    return out
def main()->int:
    p=argparse.ArgumentParser();p.add_argument('--study-root',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    root=a.study_root;pre=root/'pre-entropy';gen=pre/'generator'
    common_path=root/'common-substrate/COMMON-SUBSTRATE-QUALIFICATION-AMENDMENT-01-FREEZE.json'
    random_path=root/'RANDOMNESS-DERIVATION-SPEC.json';design_path=root/'SUBSTRATE-STUDIES-V2-DESIGN-PACKAGE-MANIFEST-R2.json'
    stats_path=pre/'V2-STATISTICAL-REQUALIFICATION-RUN-02.json';qual_path=pre/'GENERATOR-IMPLEMENTATION-QUALIFICATION-RUN-04.json'
    common=json.loads(common_path.read_text());random=json.loads(random_path.read_text());stats=json.loads(stats_path.read_text());qual=json.loads(qual_path.read_text())
    templates=json.loads((pre/'PROGRAM-FAMILY-TEMPLATES.json').read_text());caps=json.loads((pre/'POPULATION-CAPACITIES.json').read_text())
    counts=Counter(x['study'] for x in templates['families']);unique={(x['study'],x['stratum']) for x in templates['families']}
    cap_ok=all(x['formal']+x['reserve']+x['pilot']+x['retired']==x['candidates_per_stratum'] and x['strata']*x['candidates_per_stratum']==x['total'] for x in caps['studies'].values())
    oracle_imports=imports(gen/'independent_oracle_builder.py');verifier_imports=imports(gen/'candidate_verifier.py')
    checks={
      'common_substrate_frozen_pass':common['status']=='FROZEN_PASS' and common['qualification']['COMMON_SUBSTRATE']=='FROZEN_PASS',
      'common_substrate_hash':sha(common_path)=='f3a76f61a6b24b3ef510deca30808d63c7dbe27112a5bce32b55d718834a16c2',
      'design_r2_hash':sha(design_path)=='9815106a8a14cf708730a96fb295d173d2fbc4321f462b0fef9de32a5d56bffa',
      'randomness_spec_hash':sha(random_path)=='701e52a65cd2cbb0062d0aaa8facd6cbef84dbd9efc062dea7ce72251f488c88',
      'entropy_event_future_and_generation_closed':random['status']=='FROZEN_PROSPECTIVE_EVENT_NOT_YET_OCCURRED' and random['pre_event_local_candidate_generation']=='PROHIBITED',
      'statistical_result_hash':sha(stats_path)=='e396ef0fb1ad02e2807dd801242fd0bbbd269145871a64e8949c876dc2d91a3d',
      'statistical_requalification_pass':stats['status']=='PASS' and stats['size_pass'] and stats['power_pass'],
      'statistical_scenario_breadth':len(stats['results']['SS1-V2']['null_boundary_scenarios'])==9 and len(stats['results']['SS2-V2']['null_boundary_scenarios'])==9 and len(stats['results']['SS3-V2']['null_boundary_scenarios'])==18,
      'generator_qualification_hash':sha(qual_path)=='410dfc1df8a61a872c7be42fd6bf8ce64fb0dd2bb1ad34f8b563cb8dd0a148db',
      'generator_qualification_pass':qual['status']=='PASS' and qual['failure_count']==0 and all(qual['checks'].values()),
      'generator_all_24_families':len(qual['family_results'])==24 and all(all(v is True for k,v in row.items() if k not in ('study','stratum','family')) for row in qual['family_results']),
      'templates_24_and_8_per_study':len(templates['families'])==24 and counts=={'SS1-V2':8,'SS2-V2':8,'SS3-V2':8} and len(unique)==24,
      'population_capacities_consistent':cap_ok and [caps['studies'][s]['total'] for s in ('SS1-V2','SS2-V2','SS3-V2')]==[200,176,128],
      'construction_oracle_source_separation':'construction_builder' not in oracle_imports+verifier_imports,
      'verifier_has_no_reference_argument':'--reference' not in (gen/'candidate_verifier.py').read_text(encoding='utf-8'),
      'independent_behavior_vectors_consumed':'independent_air_view_evaluator' in (gen/'candidate_verifier.py').read_text(encoding='utf-8') and 'behavioral_vectors' in (gen/'candidate_verifier.py').read_text(encoding='utf-8'),
      'candidate_mode_requires_entropy_receipt':'VALIDATED_PUBLIC_ENTROPY' in (gen/'construction_builder.py').read_text(encoding='utf-8'),
      'toy_mode_permanent_exclusion':'PERMANENTLY-EXCLUDED-TOY-' in (gen/'construction_builder.py').read_text(encoding='utf-8'),
      'real_candidate_content_zero':qual['real_candidate_content']==0,
      'model_calls_zero':stats['model_calls']==0 and qual['model_calls']==0,
    }
    passed=all(checks.values());report={'schema_version':'alva-v2-pre-entropy-validation-v1','status':'FROZEN_PASS_READY_FOR_REVIEW' if passed else 'HOLD',
      'checks':checks,'failure_count':sum(v is not True for v in checks.values()),'statistical_requalification':'PASS' if stats['status']=='PASS' else 'HOLD',
      'generator_implementation_qualification':'PASS' if qual['status']=='PASS' else 'HOLD','real_candidate_generation':'NOT_AUTHORIZED',
      'nist_seed_derivation':'WAIT_UNTIL_EVENT','model_calls':0,'pilot':'NOT_AUTHORIZED','formal':'NOT_AUTHORIZED','reviewer_close':'PENDING'}
    a.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps(report,indent=2));return 0 if passed else 2
if __name__=='__main__':raise SystemExit(main())
