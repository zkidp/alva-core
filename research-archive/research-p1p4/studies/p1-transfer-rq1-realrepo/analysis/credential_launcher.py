"""Credentials remain in child-process memory only; development launcher."""
import json
import os
from pathlib import Path
import subprocess
import sys

def main():
    mode=sys.argv[1]
    if mode not in ('smoke','formal'): raise SystemExit('UNKNOWN_PHASE')
    values=json.loads(sys.stdin.readline())
    if set(values)!={'OPENAI_API_KEY','DEEPSEEK_API_KEY'} or not all(isinstance(v,str) and v for v in values.values()): raise SystemExit(2)
    root=Path(__file__).resolve().parents[1]
    env=os.environ.copy(); env.update(values)
    schedule='SMOKE-SCHEDULE.json' if mode=='smoke' else 'EXECUTION-SCHEDULE.json'
    settings='DEVELOPMENT-SETTINGS.json' if mode=='smoke' else 'FORMAL-SETTINGS.json'
    if mode=='formal':
        from formal_gate import validate_freeze
        validate_freeze(root/'protocol'/schedule,root/'protocol'/settings)
    log=Path('/srv/alva/execution/p1-transfer')/(mode+'-process.log')
    with log.open('xb') as handle:
        os.chmod(log,0o600)
        child=subprocess.Popen([sys.executable,str(root/'analysis/run_transfer.py'),'--schedule',str(root/'protocol'/schedule),'--settings',str(root/'protocol'/settings)],stdin=subprocess.DEVNULL,stdout=handle,stderr=handle,env=env,start_new_session=True)
    print(json.dumps({'status':'LAUNCHED','pid':child.pid,'mode':mode}))

if __name__=='__main__': main()
