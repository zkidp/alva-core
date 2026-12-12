#!/usr/bin/env python3
"""Generic four-way semantic consistency validator for bounded P2 records."""
from __future__ import annotations
import json,re,sys
from pathlib import Path

def validate_record(row):
    errors=[]; layers=("public_claims","obligation_claims","reference_claims","evaluator_claims")
    for dimension in row["dimensions"]:
        vals={k:row[k].get(dimension) for k in layers}
        present={json.dumps(v,sort_keys=True) for v in vals.values() if v is not None}
        if len(present)>1: errors.append({"record_id":row["record_id"],"dimension":dimension,"values":vals})
    text=row["public_change_request"]
    for term in row.get("required_public_terms",[]):
        if term not in text: errors.append({"record_id":row["record_id"],"dimension":"public_text_term","missing":term})
    return errors
def validate_package(data):
    errors=[]
    for row in data["records"]: errors.extend(validate_record(row))
    return {"status":"PASS" if not errors else "FAIL","records":len(data["records"]),"errors":errors,"model_calls_executed":0}
def main():
    p=Path(sys.argv[1]); out=validate_package(json.loads(p.read_text(encoding="utf-8"))); print(json.dumps(out,sort_keys=True)); return 0 if out["status"]=="PASS" else 2
if __name__=="__main__":sys.exit(main())
