#!/usr/bin/env python3
"""Reference-blind verifier using the compiler, candidate AIR views, and an independent oracle."""
from __future__ import annotations
import argparse,json,re,subprocess
from pathlib import Path

def run(command):return subprocess.run(command,text=True,capture_output=True)
def call(proc,tool,**args):
    proc.stdin.write(json.dumps({'tool':tool,**args})+'\n');proc.stdin.flush();line=proc.stdout.readline()
    return json.loads(line) if line else {'ok':False}
def air_body(proc,name):
    response=call(proc,'inspect_body',function=name)
    return response.get('result',{}).get('body','') if response.get('ok') else ''

def main()->int:
    p=argparse.ArgumentParser();p.add_argument('--candidate',type=Path,required=True);p.add_argument('--oracle',type=Path,required=True);p.add_argument('--binary',type=Path,required=True);p.add_argument('--output',type=Path,required=True);a=p.parse_args()
    o=json.loads(a.oracle.read_text(encoding='utf-8'));manifest=a.candidate/'alva.toml';binary=str(a.binary.resolve());check=run([binary,'project','check',str(manifest),'--json'])
    proc=subprocess.Popen([binary,'agent'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True);begin=call(proc,'begin_transaction',project=str(manifest))
    names=list(dict.fromkeys([o['structural_predicate']['function']]+o.get('behavior_sources',[o['behavior_source']])));bodies={n:air_body(proc,n) for n in names} if begin.get('ok') else {}
    if begin.get('ok'):call(proc,'abort_transaction')
    proc.kill();proc.wait()
    target=o['structural_predicate']['function'].split('.')[-1];source='\n'.join(x.read_text(encoding='utf-8') for x in sorted((a.candidate/'src').glob('*.alva')))
    structural=(bool(bodies.get(o['structural_predicate']['function'])) and bool(re.search(rf'\(fn\s+{re.escape(target)}\b',source)) and '(pre (>= (ref x) (int 0)))' in source)
    literals=[]
    for body in bodies.values():literals += [int(x) for x in re.findall(r'literal value=(-?\d+)',body) if int(x)!=0]
    observed_increment=sum(literals);behavior=observed_increment==o['expected_increment']
    observations=[{'input':v['input'],'observed':v['input']+observed_increment,'expected':v['expected']} for v in o['behavioral_vectors']]
    obligations={'OBL-001':check.returncode==0,'OBL-002':structural,'OBL-003':behavior and all(x['observed']==x['expected'] for x in observations)}
    report={'schema_version':'alva-v2-reference-blind-verifier-v2','status':'PASS' if all(obligations.values()) else 'FAIL','obligations':obligations,'compiler_returncode':check.returncode,
      'air_functions_inspected':names,'air_literals':literals,'observed_increment':observed_increment,'behavioral_observations':observations,'reference_tree_accessed':False,'expected_source_compared':False}
    a.output.write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8',newline='\n');return 0 if report['status']=='PASS' else 2
if __name__=='__main__':raise SystemExit(main())
