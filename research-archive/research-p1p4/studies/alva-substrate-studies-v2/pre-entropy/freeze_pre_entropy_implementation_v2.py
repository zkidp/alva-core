#!/usr/bin/env python3
"""Additively supersede the pre-entropy freeze after Amendment 02."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main():
    root=Path(__file__).resolve().parent;output=root/'PRE-ENTROPY-IMPLEMENTATION-FREEZE-02.json'
    files=[p for p in root.rglob('*') if p.is_file() and p!=output and '__pycache__' not in p.parts and p.suffix!='.pyc']
    artifacts={p.relative_to(root).as_posix():sha(p) for p in sorted(files)}
    report={'schema_version':'alva-v2-pre-entropy-implementation-freeze-v2','status':'FROZEN_PASS_READY_FOR_REVIEW',
      'supersedes':'PRE-ENTROPY-IMPLEMENTATION-FREEZE.json','supersession_reason':'Amendment 02 independent behavioral oracle and all-24-family qualification',
      'artifact_raw_sha256':artifacts,'external_bindings':{
        '../common-substrate/COMMON-SUBSTRATE-QUALIFICATION-AMENDMENT-01-FREEZE.json':'f3a76f61a6b24b3ef510deca30808d63c7dbe27112a5bce32b55d718834a16c2',
        '../RANDOMNESS-DERIVATION-SPEC.json':'701e52a65cd2cbb0062d0aaa8facd6cbef84dbd9efc062dea7ce72251f488c88',
        '../SUBSTRATE-STUDIES-V2-DESIGN-PACKAGE-MANIFEST-R2.json':'9815106a8a14cf708730a96fb295d173d2fbc4321f462b0fef9de32a5d56bffa'},
      'outcomes':{'statistical_requalification':'PASS','generator_implementation':'PASS','zero_model_qualification':'PASS_24_OF_24_FAMILIES','independent_behavioral_oracle':'PASS','population_capacity':'FROZEN','common_substrate':'FROZEN_PASS'},
      'real_candidate_generation':'NOT_AUTHORIZED','nist_seed_derivation':'WAIT_UNTIL_EVENT','model_calls':0,'pilot':'NOT_AUTHORIZED','formal':'NOT_AUTHORIZED','reviewer_close':'PENDING'}
    output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n');print(json.dumps({'status':report['status'],'artifact_count':len(artifacts)},indent=2))
if __name__=='__main__':main()
