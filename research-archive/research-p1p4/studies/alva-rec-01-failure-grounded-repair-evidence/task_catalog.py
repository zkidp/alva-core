"""Fresh prospective task catalogue for ALVA-REC-01.

The catalogue is deliberately data-driven.  Each generated project is a new
repair state and each public/hidden/regression probe is fixed before execution.
"""
from __future__ import annotations


def contract_tasks():
    cases = [
        ("invoice", "render_amount", "locale", "'fr'", "f'{value} EUR' if locale == 'fr' else f'${value}'", "12", "'fr'", "'12 EUR'", "'$12'"),
        ("labels", "style_label", "uppercase", "True", "value.upper() if uppercase else value.lower()", "'Ab'", "True", "'AB'", "'ab'"),
        ("routing", "route_key", "prefix", "'prod'", "f'{prefix}:{value}'", "'job'", "'prod'", "'prod:job'", "'default:job'"),
        ("metrics", "format_metric", "precision", "2", "f'{value:.{precision}f}'", "3.14159", "2", "'3.14'", "'3'"),
        ("alerts", "format_alert", "severity", "'high'", "f'{severity}|{value}'", "'disk'", "'high'", "'high|disk'", "'normal|disk'"),
        ("links", "build_link", "secure", "True", "('https://' if secure else 'http://') + value", "'host'", "True", "'https://host'", "'http://host'"),
    ]
    rows=[]
    for i,(domain,func,param,custom,expr,value,arg,expected,default_expected) in enumerate(cases,1):
        core=f"def {func}(value, {param}):\n    return {expr}\n"
        default = "False" if param in {"uppercase","secure"} else ({"locale":"'en'","prefix":"'default'","precision":"0","severity":"'normal'"}[param])
        api=(f"from core import {func}\n\ndef apply(value, {param}={default}):\n"
             f"    return {func}(value)\n")
        ref=api.replace(f"{func}(value)",f"{func}(value, {param})")
        rows.append({
            "id":f"REC-CONTRACT-{i:02d}","failure_family":"CROSS_MODULE_CONTRACT_MISMATCH","task_family":domain,
            "task":f"Repair the {domain} API so apply({param}=...) honors the requested value while preserving its documented default behavior.",
            "base":{"core.py":core,"api.py":api},"reference":{"core.py":core,"api.py":ref},
            "entrypoint":"api.apply",
            "public":[("PUB-CUSTOM",f"api.apply({value}, {arg})",eval(expected))],
            "hidden":[("HID-DEFAULT",f"api.apply({value})",eval(default_expected)),("HID-CUSTOM-ALT",f"api.apply({value}, {arg})",eval(expected))],
            "regression":[("REG-IMPORT","callable(api.apply)",True)],
        })
    return rows


def propagation_tasks():
    cases = [
        ("reports","limit_items","limit","2","','.join(values[:limit])","['a','b','c']","'a,b'","'a,b,c'"),
        ("messages","case_text","uppercase","True","value.upper() if uppercase else value.lower()","'Ab'","'AB'","'ab'"),
        ("exports","include_header","header","True","('HEADER\\n' if header else '') + value","'row'","'HEADER\\nrow'","'row'"),
        ("queries","quote_value","quoted","True","repr(value) if quoted else value","'abc'","\"'abc'\"","'abc'"),
        ("paths","normalize_path","trailing","True","value.rstrip('/') + ('/' if trailing else '')","'/tmp//'","'/tmp/'","'/tmp'"),
        ("records","select_fields","compact","True","{k:v for k,v in value.items() if (not compact or v is not None)}","{'a':1,'b':None}","{'a':1}","{'a':1,'b':None}"),
    ]
    rows=[]
    for i,(domain,func,param,arg,expr,value,expected,default_expected) in enumerate(cases,1):
        default="False" if param not in {"limit"} else "3"
        core=f"def {func}({'values' if param=='limit' else 'value'}, {param}={default}):\n    return {expr}\n"
        middle=f"from core import {func}\n\ndef prepare(value):\n    return {func}(value)\n"
        api=f"from middle import prepare\n\ndef run(value, {param}={default}):\n    return prepare(value)\n"
        ref_middle=f"from core import {func}\n\ndef prepare(value, {param}={default}):\n    return {func}(value, {param})\n"
        ref_api=f"from middle import prepare\n\ndef run(value, {param}={default}):\n    return prepare(value, {param})\n"
        rows.append({
            "id":f"REC-PROP-{i:02d}","failure_family":"MISSING_CALLER_PROPAGATION","task_family":domain,
            "task":f"Repair the {domain} call chain so run({param}=...) propagates the public option through every caller while retaining the default.",
            "base":{"core.py":core,"middle.py":middle,"api.py":api},"reference":{"core.py":core,"middle.py":ref_middle,"api.py":ref_api},
            "entrypoint":"api.run",
            "public":[("PUB-PROPAGATION",f"api.run({value}, {arg})",eval(expected))],
            "hidden":[("HID-DEFAULT",f"api.run({value})",eval(default_expected)),("HID-OPTION",f"api.run({value}, {arg})",eval(expected))],
            "regression":[("REG-CALLABLE","callable(api.run)",True)],
        })
    return rows


def ordering_tasks():
    cases = [
        ("balances","apply_delta","state['balance'] += amount","state['events'].append(state['balance'])","{'balance':10,'events':[]}","5","[15]"),
        ("queues","enqueue","state['items'].append(value)","state['sizes'].append(len(state['items']))","{'items':[],'sizes':[]}","'x'","[1]"),
        ("flags","enable","state['enabled'] = True","state['history'].append(state['enabled'])","{'enabled':False,'history':[]}","None","[True]"),
        ("inventory","reserve","state['available'] -= amount","state['snapshots'].append(state['available'])","{'available':8,'snapshots':[]}","3","[5]"),
        ("versions","advance","state['version'] += 1","state['seen'].append(state['version'])","{'version':4,'seen':[]}","None","[5]"),
        ("sessions","touch","state['last'] = value","state['audit'].append(state['last'])","{'last':'old','audit':[]}","'new'","['new']"),
    ]
    rows=[]
    for i,(domain,func,update,record,state,arg,expected) in enumerate(cases,1):
        param="state" if arg=="None" else "state, value" if "value" in update else "state, amount"
        call=f"workflow.{func}(state)" if arg=="None" else f"workflow.{func}(state, {arg})"
        base=f"def {func}({param}):\n    {record}\n    {update}\n    return state\n"
        ref=f"def {func}({param}):\n    {update}\n    {record}\n    return state\n"
        event_key={"balances":"events","queues":"sizes","flags":"history","inventory":"snapshots","versions":"seen","sessions":"audit"}[domain]
        rows.append({
            "id":f"REC-ORDER-{i:02d}","failure_family":"STATE_UPDATE_ORDERING","task_family":domain,
            "task":f"Repair {domain} updates so the recorded observation reflects the new state, not the prior state, without changing the public API.",
            "base":{"workflow.py":base},"reference":{"workflow.py":ref},"entrypoint":f"workflow.{func}",
            "public":[("PUB-ORDER",f"(lambda state: ({call}, state['{event_key}'])[1])({state})",eval(expected))],
            "hidden":[("HID-FINAL",f"(lambda state: ({call}, state['{event_key}'])[1])({state})",eval(expected))],
            "regression":[("REG-RETURN",f"isinstance({call.replace('state', state, 1)}, dict)",True)],
        })
    return rows


def behavioral_tasks():
    cases = [
        ("thresholds","is_alert","value > limit","value >= limit","workflow.is_alert(5,5)",True,"workflow.is_alert(4,5)",False),
        ("windows","inside","start < value < end","start <= value < end","workflow.inside(2,2,5)",True,"workflow.inside(5,2,5)",False),
        ("discounts","discount","max(0, value-amount-1)","max(0, value-amount)","workflow.discount(10,3)",7,"workflow.discount(2,5)",0),
        ("pagination","page_count","total // size","(total + size - 1) // size","workflow.page_count(11,5)",3,"workflow.page_count(10,5)",2),
        ("normalization","normalize","value.strip().lower().replace('  ',' ')","' '.join(value.strip().lower().split())","workflow.normalize(' A   B ')",'a b',"workflow.normalize(' X ')",'x'),
        ("retention","retain","values[-limit:] if limit else values","values[-limit:] if limit > 0 else []","workflow.retain([1,2,3],0)",[],"workflow.retain([1,2,3],2)",[2,3]),
    ]
    signatures=["value, limit","value, start, end","value, amount","total, size","value","values, limit"]
    rows=[]
    for i,(domain,func,wrong,right,pub_expr,pub_expected,hid_expr,hid_expected) in enumerate(cases,1):
        base=f"def {func}({signatures[i-1]}):\n    return {wrong}\n";ref=base.replace(wrong,right)
        rows.append({
            "id":f"REC-BEHAV-{i:02d}","failure_family":"PUBLIC_BEHAVIORAL_MISMATCH","task_family":domain,
            "task":f"Repair the documented boundary behavior of {domain} while preserving ordinary inputs.",
            "base":{"workflow.py":base},"reference":{"workflow.py":ref},"entrypoint":f"workflow.{func}",
            "public":[("PUB-BOUNDARY",pub_expr,pub_expected)],
            "hidden":[("HID-ORDINARY",hid_expr,hid_expected)],
            "regression":[("REG-CALLABLE",f"callable(workflow.{func})",True)],
        })
    return rows


TASKS = contract_tasks() + propagation_tasks() + ordering_tasks() + behavioral_tasks()
assert len(TASKS) == 24
