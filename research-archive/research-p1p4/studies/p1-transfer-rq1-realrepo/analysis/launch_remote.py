"""Send authorized credentials through SSH stdin, never files/logs/argv.

Local operator supplies SSH and DeepSeek secrets at echo-disabled prompts.
Only the unique API-key token is read from the authorized OpenAI private file.
Uses existing verified OpenSSH known_hosts. No automatic host-key acceptance.
"""
import argparse
import getpass
import json
from pathlib import Path
import re
import sys
import paramiko

def main():
    ap=argparse.ArgumentParser(); ap.add_argument('--openai-key-file',type=Path,required=True); ap.add_argument('--mode',choices=['smoke','formal'],default='smoke')
    args=ap.parse_args()
    keys=set(re.findall(r'sk-[A-Za-z0-9_-]+',args.openai_key_file.read_text(encoding='utf-8')))
    if len(keys)!=1: raise SystemExit('OPENAI_KEY_SELECTION_NOT_UNIQUE')
    ssh_password=getpass.getpass('Execution-host password (not stored): ')
    ds=getpass.getpass('DeepSeek API key (not stored): ')
    client=paramiko.SSHClient(); client.load_host_keys(str(Path.home()/'.ssh/known_hosts'))
    client.connect('<server>',port=2222,username='zeke',password=ssh_password,allow_agent=False,look_for_keys=False)
    try:
        bundle='development' if args.mode=='smoke' else 'formal-bundle'
        command='/srv/alva/execution/p1-transfer/.venv/bin/python /srv/alva/execution/p1-transfer/'+bundle+'/studies/p1-transfer-rq1-realrepo/analysis/credential_launcher.py '+args.mode
        stdin,stdout,stderr=client.exec_command(command)
        stdin.write(json.dumps({'OPENAI_API_KEY':next(iter(keys)),'DEEPSEEK_API_KEY':ds})+'\n'); stdin.flush(); stdin.channel.shutdown_write()
        # Launcher output is limited to fixed status and PID; never proxy raw
        # stderr that could contain environment details from external libraries.
        raw=stdout.read().decode(); code=stdout.channel.recv_exit_status()
        if code: print(json.dumps({'status':'LAUNCH_FAILED','returncode':code})); return code
        value=json.loads(raw); print(json.dumps({k:value[k] for k in ('status','pid','mode')}))
    finally: client.close()
    return 0

if __name__=='__main__': sys.exit(main())
