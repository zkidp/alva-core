from __future__ import annotations
import json,re
FORBIDDEN=("air_entity_id","air_revision","recovery_context","hidden_reference","transaction_authority")
def boundary_audit(snapshot):
    raw=json.dumps(snapshot,sort_keys=True).lower(); hits=[x for x in FORBIDDEN if x in raw]
    # Conventional qualified names are permitted; AIR handles use the module:/fn: form.
    if re.search(r"module:[^\s\"]+/fn:",raw): hits.append("air_handle_pattern")
    return {"status":"PASS" if not hits else "FAIL","forbidden_hits":hits,"operative_authority":snapshot.get("authority"),"shadow_air_audit":"NOT_PERFORMED"}
