#!/usr/bin/env python3
"""Additive Amendment-03 freeze; preserves earlier freezes and statistical evidence."""
from __future__ import annotations
import hashlib,json
from pathlib import Path

def sha(path:Path)->str:return hashlib.sha256(path.read_bytes()).hexdigest()
def main()->int:
    pre=Path(__file__).resolve().parent;root=pre.parent
    paths=[pre/'PRE-ENTROPY-IMPLEMENTATION-AMENDMENT-03.json',pre/'PROGRAM-FAMILY-TEMPLATES.json',pre/'POPULATION-CAPACITIES.json',
      pre/'generator/GENERATOR-ALLOWED-INPUT-MANIFEST.json',pre/'generator/construction_builder.py',pre/'generator/independent_oracle_builder.py',pre/'generator/candidate_verifier.py',pre/'generator/mutation_generator.py',pre/'generator/structural_fingerprint.py',pre/'qualify_generator_implementation.py',
      pre/'GENERATOR-IMPLEMENTATION-QUALIFICATION-RUN-07.json',root/'RANDOMNESS-DERIVATION-SPEC.json',root/'SUBSTRATE-STUDIES-V2-DESIGN-PACKAGE-MANIFEST-R2.json',root/'COMMON-SUBSTRATE-FREEZE.json',pre/'V2-STATISTICAL-REQUALIFICATION-RUN-02.json']
    report={'schema_version':'alva-v2-pre-entropy-implementation-freeze-v3','status':'FROZEN_PASS_READY_FOR_NARROW_REVIEW','supersedes':'PRE-ENTROPY-IMPLEMENTATION-FREEZE-02.json','supersession_reason':'Amendment 03 real family semantics and internal public-entropy seed derivation',
      'artifact_sha256':{str(x.relative_to(root)):sha(x) for x in paths},'qualification':{'families':'PASS_24_OF_24_REAL_DISPATCH','SS2_graph_motifs':'PASS_8_OF_8','SS3_algebra_packages':'PASS_8_OF_8','researcher_seed_cli':'REJECTED','real_candidate_content':0,'model_calls':0},
      'preserved_evidence':{'statistical_requalification':'UNCHANGED_PASS','common_substrate':'UNCHANGED_FROZEN_PASS','previous_freezes':'APPEND_ONLY'},'execution':{'pilot':'NOT_AUTHORIZED','formal':'NOT_AUTHORIZED','real_candidate_generation':'NOT_AUTHORIZED'}}
    (pre/'PRE-ENTROPY-IMPLEMENTATION-FREEZE-03.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n');return 0
if __name__=='__main__':raise SystemExit(main())
