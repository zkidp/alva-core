"""Use authorized credentials in memory and encrypted stdin only."""
import argparse
import getpass
import json
from pathlib import Path
import re
import paramiko

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--openai-key-file',type=Path,required=True); args=ap.parse_args()
    keys=set(re.findall(r'sk-[A-Za-z0-9_-]+',args.openai_key_file.read_text(encoding='utf-8')))
    if len(keys)!=1: raise SystemExit('OPENAI_KEY_SELECTION_NOT_UNIQUE')
    password=getpass.getpass('Execution-host password (not stored): ')
    ds=getpass.getpass('DeepSeek API key (not stored): ')
    client=paramiko.SSHClient(); client.load_host_keys(str(Path.home()/'.ssh/known_hosts'))
    client.connect('<server>',port=2222,username='zeke',password=password,allow_agent=False,look_for_keys=False)
    try:
        command='/srv/alva/execution/p1-transfer/.venv/bin/python /srv/alva/execution/p1-transfer/resume-01/studies/p1-transfer-rq1-realrepo/execution-resume-01/launch.py'
        stdin,stdout,stderr=client.exec_command(command)
        stdin.write(json.dumps({'OPENAI_API_KEY':next(iter(keys)),'DEEPSEEK_API_KEY':ds})+'\n'); stdin.flush(); stdin.channel.shutdown_write()
        raw=stdout.read().decode(); code=stdout.channel.recv_exit_status()
        if code: print(json.dumps({'status':'LAUNCH_FAILED','returncode':code})); return
        value=json.loads(raw); print(json.dumps({k:value[k] for k in ('status','pid','mode')}))
    finally: client.close()

if __name__=='__main__': main()
