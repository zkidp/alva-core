import argparse, json, shutil, tempfile, time
from pathlib import Path
from integrations.benchmark_runtime_v2.sandbox import SDK
from integrations.codex.maintenance_evaluator import LinuxProjectEvaluator
from integrations.codex.maintenance_host import AgentProcess, MaintenanceHost, project_source_loader
from integrations.codex.maintenance_context import ContextHost

def run(args, size):
    with tempfile.TemporaryDirectory() as tmp:
        p=Path(tmp)
        shutil.copytree(args.corpus/size/'src',p/'src')
        manifest=p/'alva.toml'
        text=(args.corpus/size/'alva.toml').read_text()
        manifest.write_text(text+'\n"probe" = "probe.alva"\n"clients" = "clients.alva"\n"outside" = "outside.alva"\n')
        (p/'probe.alva').write_text('module probe version "1"; export calc, classify, State, stable; fn stable(x: State) -> i64 pure { 7 } fn unused() -> i64 pure { 0 } type State = enum { idle }; fn calc(x: i64) -> i64 pure { x } fn classify(x: State) -> i64 pure { match State x { idle => 1 } }')
        (p/'clients.alva').write_text('module clients version "1"; dep probe "1"; '+''.join(f'fn f{i}() -> i64 pure {{ probe.calc({i}) }}\n' for i in range(6)))
        (p/'outside.alva').write_text('module outside version "1"; dep probe "1"; fn noise() -> string pure { "wp0b-marker" } fn caller(x: probe.State) -> i64 pure { probe.stable(x) }')
        files=['outside.alva','alva.toml' ,'probe.alva','clients.alva',*[str(x.relative_to(p)) for x in (p/'src').glob('*.alva')]]
        sdk=SDK(args.alva,args.toolchain,args.registry)
        host=ContextHost(MaintenanceHost(lambda:AgentProcess(args.alva),manifest,
            {"component_modules":["probe","clients"]},project_source_loader(manifest,files),
            LinuxProjectEvaluator(sdk,"buildsys"),projection="compact"),semantic_search=True)
        def invoke(tool, status, **kw):
            result=host.invoke(tool,kw)
            assert result['status']==status,(tool,result)
            return result
        try:
            start=time.monotonic()
            invoke('read_target','READY',function='outside.noise')
            opened=time.monotonic()-start
            queries = [('name',dict(query='noise')),('fragment',dict(query='"wp0b-marker"')),
                       ('callers',dict(query='probe.stable',impact='function')),
                       ('type',dict(query='probe.State',impact='type'))]
            measurements={}
            for name, query in queries:
                times=[]; sizes=[]
                for _ in range(5):
                    start=time.monotonic()
                    result=invoke('search_functions','SEARCH',**query)
                    times.append(time.monotonic()-start)
                    sizes.append(len(json.dumps(result).encode()))
                    assert any(x['function'].startswith('outside.') for x in result['matches']), (name,result)
                measurements[name]=dict(seconds=times,bytes=sizes)
            assert invoke('read_type','TYPE',name='probe.State')['declaration'].startswith('type State')
            assert invoke('read_source','SOURCE',path='outside.alva')['content']
            start=time.monotonic()
            hits=invoke('search_functions','SEARCH',query='probe.calc',impact='function')
            duration=time.monotonic()-start
            assert len(hits['matches'])==6
            view=invoke('read_target','READY',function='probe.calc')
            for edit in [
                dict(kind="body",target="build.store.manifest_dir",source='{ "forbidden" }'),
                dict(kind="test",target="probe.check",source='test check { false }'),
                dict(kind="policy",target="probe.policy",source="change"),
            ]:
                invoke('prepare_change','REJECTED',view_id=view['view_id'],edits=[edit])
            assert not (p/'alva-air/current').exists()
            edits=[dict(kind='function',target='probe.calc',source='fn calc(x: i64, y: i64) -> i64 pure { x + y }')]
            edits += [dict(kind='body',target=f'clients.f{i}',source=f'{{ probe.calc({i}, 1) }}') for i in range(6)]
            times=[]
            for target, batch in [('probe.calc',edits),('probe.classify',[
                dict(kind='type',target='probe.State',source='type State = enum { idle, ready };'),
                dict(kind='body',target='probe.classify',source='{ match State x { idle => 1, ready => 2 } }'),
            ]),
                ('probe.calc',[dict(kind='add_function',target='probe.helper',source='fn helper(x: i64) -> i64 pure { x + 1 }'),
                               dict(kind='body',target='probe.calc',source='{ helper(x) + helper(y) }')]),
                ('probe.calc',[dict(kind='delete_function',target='probe.unused',source='')]),
            ]:
                view=invoke('read_target','READY',function=target)
                start=time.monotonic()
                prep=invoke('prepare_change','PREPARED',view_id=view['view_id'],edits=batch)
                times.append(round(time.monotonic()-start,3))
                invoke('publish_change','PUBLISHED',proposal_id=prep['proposal_id'])
            start=time.monotonic()
            types=invoke('search_functions','SEARCH',query='probe.State',impact='type')
            type_seconds=time.monotonic()-start
            assert 'probe.classify' in [x['function'] for x in types['matches']]
            print(json.dumps(dict(size=size,opened_seconds=opened,queries=measurements,prepare_seconds=times,callers_seconds=duration,type_seconds=type_seconds,callers_bytes=len(json.dumps(hits).encode()),type_bytes=len(json.dumps(types).encode()),views=[view])),flush=True)
        finally:
            host.close()

if __name__=='__main__':
    p=argparse.ArgumentParser()
    for k in ('alva','toolchain','registry','corpus'):p.add_argument('--'+k,type=lambda s:Path(s).resolve(),required=True)
    args=p.parse_args()
    for size in ('S1','S4'):run(args,size)

