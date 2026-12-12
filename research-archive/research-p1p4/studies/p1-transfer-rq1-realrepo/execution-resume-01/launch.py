"""Credential stdin only; launch the reviewed supervisor, not a new study."""
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT=Path('/srv/alva/execution/p1-transfer')
HERE=Path(__file__).resolve().parent
FROZEN=ROOT/'formal-bundle/studies/p1-transfer-rq1-realrepo'

def main():
    values=json.loads(sys.stdin.readline())
    if set(values)!={'OPENAI_API_KEY','DEEPSEEK_API_KEY'} or not all(isinstance(v,str) and v for v in values.values()): raise SystemExit(2)
    receipt=json.loads((HERE/'receipt.json').read_text())
    from resume import sha
    if receipt['head']!=receipt['origin_head'] or receipt['clean'] is not True: raise SystemExit('UNPUSHED_RESUME')
    for name,expected in receipt['files'].items():
        if sha(HERE/name)!=expected: raise SystemExit('RESUME_CODE_DRIFT')
    command=[sys.executable,str(HERE/'resume.py'),'--frozen-root',str(FROZEN)]
    checked=subprocess.run(command+['--validate-only'],stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    if checked.returncode: raise SystemExit('RESUME_PREFLIGHT_FAILED')
    env=os.environ.copy(); env.update(values)
    log=ROOT/'formal-resume-01-process.log'
    with log.open('xb') as handle:
        os.chmod(log,0o600)
        child=subprocess.Popen(command,stdin=subprocess.DEVNULL,stdout=handle,stderr=handle,env=env,start_new_session=True)
    print(json.dumps({'status':'LAUNCHED','pid':child.pid,'mode':'formal-resume-01'}))

if __name__=='__main__': main()
