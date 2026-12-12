#!/usr/bin/env python3
import json, re
EXEC='/home/ubuntu/replay/confirmatory/execution'
runlog=json.load(open(EXEC+'/RUNLOG.json'))
MUT=('create_literal','create_reference','create_call','create_binding','create_block',
     'create_if','create_binary','create_query','construct_expression','append_step',
     'replace_expression','add_function','change_field','rename_entity','add_field',
     'add_record_field','add_param','add_call_arg','set_effect','add_cap','update_record_fields')
TARGET_RE=re.compile(r'(?:entity|function|field|name|kind|parent|child|path|record|symbol|callee|target)=([^\s&]+)')

def summarize(rid):
    r=next(x for x in runlog if x['run_id']==rid)
    rd=EXEC+'/'+r['task']+'/'+r['arm'].lower()+'/run-%02d'%r['rep']
    sess=rd+'/session.jsonl'
    muts=[]; commits=0; checks=0; builds=[]; tail=[]
    for line in open(sess, errors='replace'):
        line=line.strip()
        if not line: continue
        try: e=json.loads(line)
        except Exception: continue
        if e.get('type')!='item.completed': continue
        item=e.get('item') or {}
        cmd=item.get('command','') or ''
        agg=item.get('aggregated_output','') or ''
        ok = '"ok":true' in agg or 'exit=0' in agg
        tail.append((cmd[:150], ok))
        if 'aep.py --port' in cmd:
            m=re.search(r'aep\.py --port \d+ (\S+)', cmd)
            tn=m.group(1) if m else '?'
            if tn=='commit_transaction': commits+=1
            if tn=='check_transaction': checks+=1
            if tn in MUT and ok:
                targets=TARGET_RE.findall(cmd)
                muts.append((tn, targets[:6]))
        elif 'project check' in cmd or 'project build' in cmd:
            builds.append((cmd.split('/')[-1][:40], 'ok' if 'exit=0' in agg or 'ok' in agg.lower() else 'FAIL', agg[-120:].replace('\n',' ')))
    from collections import Counter
    ct=Counter(t for t,_ in muts)
    print('==== %s %s rep%d: commits=%d checks=%d successful_mutations=%d'%(rid, r['task'], r['rep'], commits, checks, len(muts)))
    print('  mutation tools:', dict(ct))
    seen=set(); shown=0
    for t, tg in muts:
        key=(t, tuple(tg))
        if key in seen: continue
        seen.add(key); shown+=1
        print('   ', t, tg)
        if shown>=14:
            print('    ... (+%d more distinct)'%(len(muts)-len(seen)))
            break
    for b in builds[-4:]:
        print('  build/check:', b)
    print('  tail:')
    for c,ok in tail[-6:]:
        print('   ', ('OK ' if ok else 'ERR'), c[:120].replace('\n',' '))
    print()

for rid in ('r19','r37','r49','r53','r64'):
    summarize(rid)
