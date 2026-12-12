from collections import defaultdict
import argparse, json, statistics
from pathlib import Path
import tiktoken
from integrations.codex.maintenance_host import AgentProcess, MaintenanceHost, tool_result
from benchmarks.compact_deepseek.runner import model_result

p=argparse.ArgumentParser()
p.add_argument('binary',type=Path)
p.add_argument('core',type=Path)
p.add_argument('output',type=Path)
a=p.parse_args()
rows=defaultdict(list)
for relative in ('build_system','store_split'):
    project=(a.core/'examples'/relative/'alva.toml').resolve()
    host=MaintenanceHost(lambda:AgentProcess(a.binary.resolve()),project,{'component_modules':['placeholder']},
                         lambda:{'alva.toml':project.read_bytes()}, None, projection='compact')
    native=AgentProcess(a.binary.resolve())
    def call(tool,**args):
        r=native.request('tools/call',{'name':tool,'arguments':args})
        assert not r['isError'],r
        return r['structuredContent']
    try:
        tx=call('begin_transaction',project=str(project))['transaction_id']
        snapshot=call('inspect_scope_heads',transaction_id=tx)
        nodes=snapshot['nodes']
        host.policy['component_modules']=list(k.removeprefix('module:') for k in snapshot['module_order'])
        for module in snapshot['module_order']:
            for head in nodes[snapshot['project']['modules'][module]]['slots']['functions']:
                name=module.removeprefix('module:')+'.'+nodes[head]['fields']['name']
                view=host.invoke('read_target',{'function':name})
                assert view['status']=='READY',view
                serialized=json.dumps(model_result(tool_result(view)),ensure_ascii=False)
                code=[view["code"]]
                for encoding in ('o200k_base','cl100k_base'):
                    enc=tiktoken.get_encoding(encoding)
                    count=lambda t:len(enc.encode_ordinary(t))
                    total=count(serialized); raw=sum(map(count,code))
                    rows[encoding].append(dict(function=name,total=total,code=raw,envelope=total-raw,code_fraction=raw/total))
        call('abort_transaction',transaction_id=tx)
    finally:
        host.close()
        native.close()
out={}
for key, values in rows.items():
    assert len(values)==146
    cfg=[row['code_fraction'] for row in values]
    out[key]=dict(median=statistics.median(row['envelope'] for row in values),maximum=max(row['envelope'] for row in values),
                  fraction_min=min(cfg),fraction_median=statistics.median(cfg),fraction_max=max(cfg),rows=values)
a.output.write_text(json.dumps(out,indent=2)+'\n')

