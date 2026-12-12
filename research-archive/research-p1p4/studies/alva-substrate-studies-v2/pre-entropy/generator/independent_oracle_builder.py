#!/usr/bin/env python3
"""Independent oracle builder: consumes declarative intent and P0 evidence, never a reference tree."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

def main()->int:
    p=argparse.ArgumentParser();p.add_argument('--transform',type=Path,required=True);p.add_argument('--p0-evidence',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    t=json.loads(a.transform.read_text(encoding='utf-8'));e=json.loads(a.p0_evidence.read_text(encoding='utf-8'))
    required={'schema_version','study','stratum','index','family','motif','toy_permanently_excluded','candidate_seed_sha256','study_seed_sha256','target','entry_function','behavior_source','behavior_sources','expected_increment','structural_required','family_contract','obligations'}
    if not required.issubset(t) or e.get('compiler_check')!='PASS':raise SystemExit('HOLD_ORACLE_INPUT_INVALID')
    if t['study']=='SS2-V2':
        graph=t.get('graph_motif');
        if not graph or graph['changed_node'] not in graph['nodes']:raise SystemExit('HOLD_SS2_GRAPH_MOTIF_INVALID')
        mechanical_impact={'graph_nodes':graph['nodes'],'graph_edges':graph['edges'],'changed_node':graph['changed_node'],'impacted_nodes':graph['mechanically_impacted_nodes'],'derivation':'frozen_graph_reachability_contract'}
    else:mechanical_impact=None
    algebra=t.get('algebra')
    if t['study']=='SS3-V2' and (not algebra or not all(k in algebra for k in ('P0','T1','T2','T1_then_T2','T2_then_T1','Tstar','I1','I2','conflict_truth'))):raise SystemExit('HOLD_SS3_ALGEBRA_INCOMPLETE')
    vectors=[{'input':x,'expected':x+t['expected_increment']} for x in (0,7,97)]
    oracle={'schema_version':'alva-v2-independent-oracle-v2','study':t['study'],'family':t['family'],'toy_permanently_excluded':t['toy_permanently_excluded'],
      'structural_predicate':t['structural_required'],'behavior_source':t['behavior_source'],'behavior_sources':t['behavior_sources'],'expected_increment':t['expected_increment'],'behavioral_vectors':vectors,
      'mechanical_impact_oracle':mechanical_impact,'ss3_algebra_oracle':algebra,'family_contract':t['family_contract'],
      'obligation_predicates':[{'id':'OBL-001','kind':'compiler'},{'id':'OBL-002','kind':'structural_contract'},{'id':'OBL-003','kind':'independent_behavior_or_algebra'}],
      'derivation_sha256':hashlib.sha256((json.dumps(t,sort_keys=True)+json.dumps(e,sort_keys=True)).encode()).hexdigest(),'reference_tree_consumed':False,'construction_module_imported':False}
    a.output.write_text(json.dumps(oracle,indent=2)+'\n',encoding='utf-8',newline='\n');return 0
if __name__=='__main__':raise SystemExit(main())
