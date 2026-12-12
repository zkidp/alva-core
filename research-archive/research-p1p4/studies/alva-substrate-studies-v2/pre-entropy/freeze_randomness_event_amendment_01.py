#!/usr/bin/env python3
"""Hash-freeze the prospective immediate entropy-event amendment."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
def main()->int:
    pre=Path(__file__).resolve().parent;root=pre.parent
    paths=[root/'RANDOMNESS-EVENT-DATE-AMENDMENT-01.json',root/'RANDOMNESS-DERIVATION-SPEC-02.json',pre/'generator/construction_builder.py',pre/'validate_randomness_event_amendment_01.py',pre/'PRE-ENTROPY-RANDOMNESS-AMENDMENT-01-VALIDATION.json',pre/'PRE-ENTROPY-IMPLEMENTATION-FREEZE-04.json',pre/'GENERATOR-IMPLEMENTATION-QUALIFICATION-RUN-10.json',root/'COMMON-SUBSTRATE-FREEZE.json',pre/'V2-STATISTICAL-REQUALIFICATION-RUN-02.json',root/'SUBSTRATE-STUDIES-V2-DESIGN-PACKAGE-MANIFEST-R2.json']
    validation=json.loads((pre/'PRE-ENTROPY-RANDOMNESS-AMENDMENT-01-VALIDATION.json').read_text())
    if validation['status']!='PASS':raise SystemExit('HOLD_V2_IMMEDIATE_ENTROPY_AMENDMENT_VALIDATION_FAILED')
    report={'schema_version':'alva-v2-randomness-event-amendment-freeze-v1','status':'FROZEN_PASS_READY_FOR_NARROW_REVIEW','event_time_utc':'2026-09-06T04:00:00.000Z','event_time_unix_milliseconds':1788667200000,'frozen_before_event_required':True,'artifact_sha256':{str(x.relative_to(root)):sha(x) for x in paths},'exact_r2_sha256':'9815106a8a14cf708730a96fb295d173d2fbc4321f462b0fef9de32a5d56bffa','historical_frozen_artifacts_modified':0,'real_candidate_content':0,'model_calls':0,'pilot':'NOT_AUTHORIZED','formal':'NOT_AUTHORIZED','reviewer_approved':False}
    (pre/'PRE-ENTROPY-RANDOMNESS-AMENDMENT-01-FREEZE.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n');return 0
if __name__=='__main__':raise SystemExit(main())
