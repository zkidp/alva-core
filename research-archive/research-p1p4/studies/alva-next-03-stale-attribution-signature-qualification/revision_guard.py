"""Prospective common-path revision format guard."""
from __future__ import annotations
import re
HEX=re.compile(r'^[0-9a-f]{64}$')
REVISION_TOOLS={'read','search','edit_exact','check','test','finish'}
def dispatch_guarded(host,name,args):
    if name in REVISION_TOOLS:
        value=args.get('revision')
        if not isinstance(value,str) or HEX.fullmatch(value) is None:
            return {'ok':False,'error':{'code':'INVALID_REVISION_FORMAT','expected':'64 lowercase hexadecimal characters','received_length':len(value) if isinstance(value,str) else None}},None
    answer=host.dispatch(name,args);terminal=None
    if isinstance(answer,dict) and answer.get('error',{}).get('code')=='STALE_REVISION':terminal='STALE_CONFLICT'
    if name=='finish' and answer.get('ok'):terminal='MODEL_FINISHED'
    return answer,terminal
