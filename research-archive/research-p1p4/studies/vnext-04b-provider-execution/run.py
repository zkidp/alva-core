"""Additive one-attempt Chat Completions transport for frozen 04B episodes.

No prompt conversion, retries, model substitutions, parallel cases, or changes
to frozen Episode/core. Initial HTTP bodies are the original file bytes.
"""
from __future__ import annotations
import argparse
import copy
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
FROZEN = HERE.parent / 'vnext-04b-fresh-recovery-snapshot'
sys.path.insert(0, str(FROZEN))
from harness import digest, encoded, files, read, save, graph, authority
from session import Episode
from qualify import BUDGET, CORE_SHA
from analysis.evaluator import evaluate

ENDPOINT = 'https://api.openai.com/v1/chat/completions'
START = '1d07389717866de89d584da28b882e8c5dec3125'


def exclusive(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open('xb') as f:
        f.write(data)


def load_key(path):
    # Explicit user-designated file only; never print or persist its contents.
    for line in path.read_text('utf-8-sig').splitlines():
        line = line.strip()
        if not line or line.startswith('#'):
            continue
        if '=' in line:
            name, value = line.split('=', 1)
            if name.strip() in ('OPENAI_API_KEY','LUNA_API_KEY','LUNA'):
                return value.strip().strip('"\'')
        if line.startswith('sk-'):
            return line
    raise ValueError('No Luna API credential found in the designated file')


def usage_of(response):
    usage = response.get('usage')
    if not isinstance(usage, dict):
        return None
    keys = ('prompt_tokens','completion_tokens','total_tokens')
    if any(type(usage.get(k)) is not int or usage[k] < 0 for k in keys):
        return None
    if usage['prompt_tokens'] + usage['completion_tokens'] != usage['total_tokens']:
        return None
    return {'input_tokens':usage['prompt_tokens'],'output_tokens':usage['completion_tokens'],
            'total_tokens':usage['total_tokens'],'raw':usage}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


class Provider:
    def __init__(self, key):
        self.key = key
        self.opener = urllib.request.build_opener(NoRedirect())

    def request(self, body, folder, ordinal, timeout):
        prefix = folder / 'attempts' / f'{ordinal:03d}'
        exclusive(prefix.with_suffix('.request.json'), body)
        save(prefix.with_suffix('.started.json'), {'ordinal':ordinal,'request_sha256':digest(body),
             'started_unix':time.time(),'endpoint':ENDPOINT,'attempt':1,'status':'PENDING'})
        request = urllib.request.Request(ENDPOINT, data=body, method='POST',
                  headers={'Authorization':'Bearer '+self.key,'Content-Type':'application/json'})
        started=time.monotonic(); raw=None; status=None; headers={}; error=None
        try:
            with self.opener.open(request, timeout=max(0.001,timeout)) as response:
                raw=response.read();status=response.status
                headers={k:v for k,v in response.headers.items() if k.lower() in ('x-request-id','openai-processing-ms','content-type')}
        except urllib.error.HTTPError as exc:
            status=exc.code;raw=exc.read()
            headers={k:v for k,v in exc.headers.items() if k.lower() in ('x-request-id','content-type')}
        except Exception as exc:
            error=type(exc).__name__  # never serialize request headers or key
        if raw is not None:
            exclusive(prefix.with_suffix('.response.raw'),raw)
        try:
            value=json.loads(raw) if raw is not None else {}
            if not isinstance(value,dict):value={}
        except (ValueError,UnicodeError):
            value={}
        usage=usage_of(value)
        metadata={'ordinal':ordinal,'http_status':status,'transport_exception_type':error,
                  'request_sha256':digest(body),'response_sha256':digest(raw) if raw is not None else None,
                  'response_id':value.get('id'),'response_model':value.get('model'),'usage':usage,
                  'response_headers':headers,'wall_seconds':time.monotonic()-started,
                  'finished_unix':time.time(),'automatic_retries':0}
        save(prefix.with_suffix('.receipt.json'),metadata)
        return value,metadata


def continuation(first, messages, usage):
    body=copy.deepcopy(first)
    body['messages']=messages
    body['max_completion_tokens']=min(8192,BUDGET['output_tokens']-usage['output_tokens'],
                                       BUDGET['total_tokens']-usage['total_tokens'])
    return encoded(body)


def tool_arguments(call, schemas):
    """Validate declared JSON shape without repairing arguments or tool names."""
    name=call.get('function',{}).get('name')
    try:
        arguments=json.loads(call.get('function',{}).get('arguments',''))
    except (TypeError,ValueError):
        return name,None,'HOST_INVALID_TOOL_JSON'
    if not isinstance(arguments,dict):
        return name,None,'HOST_INVALID_TOOL_ARGUMENTS'
    schema=schemas.get(name)
    if schema is None:
        return name,arguments,'HOST_TOOL_NOT_EXPOSED'
    if not set(schema.get('required',[])) <= set(arguments):
        return name,arguments,'HOST_INVALID_TOOL_ARGUMENTS'
    if not set(arguments) <= set(schema['properties']):
        return name,arguments,'HOST_INVALID_TOOL_ARGUMENTS'
    for key,value in arguments.items():
        kind=schema['properties'][key]['type']
        if kind=='string' and not isinstance(value,str):
            return name,arguments,'HOST_INVALID_TOOL_ARGUMENTS'
        if kind=='array' and (not isinstance(value,list) or any(not isinstance(v,str) for v in value)):
            return name,arguments,'HOST_INVALID_TOOL_ARGUMENTS'
    return name,arguments,None


def execute_loop(episode, first_bytes, provider, folder):
    first=json.loads(first_bytes)
    assert first==episode.first_request
    messages=copy.deepcopy(first['messages'])
    schemas={t['function']['name']:t['function']['parameters'] for t in first['tools']}
    attempts=[];tools=[];terminal=None;usage_complete=True
    while terminal is None:
        if not episode.budget_available(for_new_request=True):
            terminal='BUDGET_EXHAUSTED';break
        ordinal=len(attempts)+1
        body=first_bytes if ordinal==1 else continuation(first,messages,episode.usage)
        response,receipt=provider.request(body,folder,ordinal,
                            BUDGET['wall_seconds']-(time.monotonic()-episode.started))
        attempts.append(receipt)
        usage=receipt['usage']
        if usage is None:
            episode.usage['provider_requests']+=1
            usage_complete=False
        else:
            episode.record_provider_usage(usage['total_tokens'],usage['output_tokens'])
        if receipt['http_status']!=200 or receipt['transport_exception_type']:
            terminal='PROVIDER_TRANSPORT_TERMINATED';break
        if usage is None:
            terminal='UNKNOWN_USAGE_FAIL_CLOSED';break
        if response.get('model')!='gpt-5.6-luna' or not response.get('id'):
            terminal='PROVIDER_RESPONSE_CONTRACT';break
        choices=response.get('choices')
        if not isinstance(choices,list) or len(choices)!=1 or not isinstance(choices[0].get('message'),dict):
            terminal='PROVIDER_RESPONSE_CONTRACT';break
        message=choices[0]['message']
        if message.get('role')!='assistant':
            terminal='PROVIDER_RESPONSE_CONTRACT';break
        messages.append(message)
        calls=message.get('tool_calls') or []
        if not isinstance(calls,list):
            terminal='PROVIDER_RESPONSE_CONTRACT';break
        if not calls:
            terminal='MODEL_STOPPED_WITHOUT_COMMIT';break
        for call in calls:
            if not episode.budget_available():
                terminal='BUDGET_EXHAUSTED';break
            if not isinstance(call,dict) or call.get('type')!='function' or not call.get('id'):
                terminal='PROVIDER_RESPONSE_CONTRACT';break
            name,arguments,invalid=tool_arguments(call,schemas)
            before=episode.usage['tool_calls']
            native_before=len(episode.agent.history)
            history_before=len(episode.loop.conversation)
            if invalid:
                episode.usage['tool_calls']+=1
                result={'ok':False,'error_code':invalid}
            else:
                result=episode.dispatch(name,arguments)
                # Denied requests are attempts too. This adds metering only;
                # no result, transaction, or semantic operation is rewritten.
                if episode.usage['tool_calls']==before:
                    episode.usage['tool_calls']+=1
            transport_result=copy.deepcopy(result)
            if result.get('error_code')=='E_AEP_CONFLICT':
                transport_result['host_recovery_observations']=copy.deepcopy(episode.loop.conversation[history_before:])
            messages.append({'role':'tool','tool_call_id':call['id'],'content':encoded(transport_result).decode('utf-8')})
            row={'response_ordinal':ordinal,'tool_call_id':call['id'],'name':name,'arguments':arguments,
                 'result':result,'transport_result':transport_result,'invalid_arguments':invalid,
                 'metered_tool_calls':episode.usage['tool_calls']-before,
                 'native_records':copy.deepcopy(episode.agent.history[native_before:])}
            tools.append(row)
            save(folder/'tools'/f'{len(tools):03d}.json',row)
            if episode.committed:
                terminal='COMMITTED';break
        if terminal is None and choices[0].get('finish_reason') in ('length','content_filter'):
            terminal='MODEL_RESPONSE_'+choices[0]['finish_reason'].upper()
    totals=dict(episode.usage)
    if not usage_complete:
        for key in ('total_tokens','output_tokens'):
            totals[key]=None
    return {'terminal':terminal,'attempts':attempts,'tools':tools,'usage':totals,
            'known_usage_subtotal':dict(episode.usage),
            'usage_complete':usage_complete,'messages':messages,
            'wall_seconds':time.monotonic()-episode.started,'committed':episode.committed}


def run_episode(row, core, frozen_private, output, manifest, provider, task):
    folder=output/'episodes'/f'{row["ordinal"]:03d}'
    folder.mkdir(parents=True,exist_ok=False)
    save(folder/'identity.json',row)
    case_dir=frozen_private/'cases'/row['case_id']
    prefix=f'cases/{row["case_id"]}/'
    expected={k[len(prefix):]:v for k,v in manifest.items() if k.startswith(prefix)}
    source=case_dir/('input-'+row['arm'].replace('+','_')+'.json')
    body=source.read_bytes()
    episode=Episode(core,case_dir,folder/'workspace',row['arm'],expected)
    result=None
    try:
        result=execute_loop(episode,body,provider,folder)
        evaluation=evaluate(episode.binary,episode.scratch,graph(episode.binary,episode.scratch),task['final_evaluator'])
        if episode.committed:
            episode.complete_from_host_verifier('PASSED' if evaluation['joint_correctness'] else 'FAILED')
        result.update(identity=row,evaluator=evaluation,verification=episode.verification,
                      final_authority=authority(episode.scratch),initial_request_sha256=digest(body),
                      native_history=episode.agent.history,host_recovery_events=episode.loop.events)
        save(folder/'result.json',result)
    except Exception as exc:
        # A Python/native host failure is not silently recoded as agent failure.
        save(folder/'incident.json',{'type':type(exc).__name__,'message':str(exc),
             'identity':row,'attempt_receipts':len(list((folder/'attempts').glob('*.receipt.json'))),
             'action':'STOP_FOR_REPRODUCIBLE_HARNESS_DIAGNOSIS','no_retry':True})
        raise
    finally:
        episode.close()
    return result


def main():
    parser=argparse.ArgumentParser();parser.add_argument('--core',required=True,type=Path)
    parser.add_argument('--private',required=True,type=Path);parser.add_argument('--output',required=True,type=Path)
    parser.add_argument('--key-file',required=True,type=Path);args=parser.parse_args()
    core=args.core.resolve();private=args.private.resolve();output=args.output.resolve()
    # Read-only preflight, no metadata/model probe and no request before schedule.
    freeze=read(FROZEN/'freeze/FREEZE.json')
    for path,sha in freeze['public_files'].items():
        assert digest((FROZEN/path).read_bytes())==sha,path
    manifest=read(FROZEN/'freeze/PRIVATE-FILE-MANIFEST.json')['files']
    assert files(private)==manifest
    assert subprocess.check_output(['git','-C',str(core),'rev-parse','HEAD'],text=True).strip()==CORE_SHA
    assert not subprocess.check_output(['git','-C',str(core),'status','--porcelain'],text=True).strip()
    schedule=read(FROZEN/'freeze/SCHEDULE.json')
    assert len(schedule)==192
    taskmap={t['task_id']:t for t in read(private/'inputs/universe.json')}
    key=load_key(args.key_file)
    provider=Provider(key)
    output.mkdir(parents=True,exist_ok=False)
    save(output/'EXECUTION-START.json',{'freeze_commit':START,'execution_head':subprocess.check_output(
         ['git','-C',str(HERE.parents[1]),'rev-parse','HEAD'],text=True).strip(),
         'frozen_manifest_sha256':digest((FROZEN/'freeze/FREEZE.json').read_bytes()),
         'schedule_sha256':digest((FROZEN/'freeze/SCHEDULE.json').read_bytes()),
         'provider_endpoint':ENDPOINT,'started_unix':time.time(),'case_concurrency':1,
         'source_hashes':{p.name:digest(p.read_bytes()) for p in HERE.glob('*.py')},
         'automatic_retries':0,'replacements':0})
    for row in schedule:
        result=run_episode(row,core,private,output,manifest,provider,taskmap[row['task_id']])
        print(json.dumps({'ordinal':row['ordinal'],'case_id':row['case_id'],'arm':row['arm'],
                         'terminal':result['terminal'],'joint_correctness':result['evaluator']['joint_correctness'],
                         'provider_attempts':len(result['attempts']),'usage_complete':result['usage_complete']}),flush=True)
    save(output/'EXECUTION-COMPLETE.json',{'episodes':192,'ended_unix':time.time(),'status':'ALL_EPISODES_TERMINATED'})


if __name__=='__main__':main()
