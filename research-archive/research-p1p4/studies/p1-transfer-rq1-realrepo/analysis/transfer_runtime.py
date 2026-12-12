"""Thin provider/archive/rendering adapters around pinned DefaultAgent.

No replacement planning loop. Keys are read only from separate process
environment variables and are never included in config or archived headers.
"""
import copy
import hashlib
import json
import os
from pathlib import Path
import time
import urllib.error
import urllib.request

from minisweagent.exceptions import FormatError, InterruptAgentFlow, Submitted
from minisweagent.environments.docker import DockerEnvironment
from minisweagent.models.utils.actions_toolcall_response import parse_toolcall_actions_response
from renderers import render

MODEL_IDS={"openai":"gpt-5.6-luna","deepseek":"deepseek-flash"}
ENDPOINTS={"openai":"https://api.openai.com/v1/responses","deepseek":"https://api.deepseek.com/chat/completions"}
ENV_KEYS={"openai":"OPENAI_API_KEY","deepseek":"DEEPSEEK_API_KEY"}
PARAMETERS={"type":"object","properties":{"command":{"type":"string","description":"The bash command to execute"}},"required":["command"],"additionalProperties":False}
TOOL={"type":"function","name":"bash","description":"Execute a bash command","parameters":PARAMETERS,"strict":True}
LIMITS={"requests":30,"tools":100,"provider_tokens":240000,"max_output":8192,"request_bytes":1048576,"wall_seconds":1800,"request_timeout":180,"command_timeout":60}

def encoded(value):
    return (json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n").encode()

def save(path,value):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("xb") as f:
        f.write(value if isinstance(value,bytes) else encoded(value))

def stop(reason):
    raise InterruptAgentFlow({"role":"exit","content":reason,"extra":{"exit_status":reason,"submission":""}})

class ProviderModel:
    def __init__(self,provider,arm,config,archive,limits=None,transport=None):
        self.provider=provider; self.arm=arm; self.config=config
        self.archive=Path(archive); self.archive.mkdir(parents=True,exist_ok=True)
        self.limits=dict(LIMITS if limits is None else limits)
        self.transport=transport or self.http
        self.started=time.monotonic(); self.requests=0; self.usage=[]; self.events=[]; self.seen=set()

    def http(self,payload):
        key=os.environ.get(ENV_KEYS[self.provider])
        if not key: raise RuntimeError("PROVIDER_CREDENTIAL_UNAVAILABLE")
        body=encoded(payload)
        req=urllib.request.Request(ENDPOINTS[self.provider],data=body,headers={"Authorization":"Bearer "+key,"Content-Type":"application/json"},method="POST")
        with urllib.request.urlopen(req,timeout=min(self.limits["request_timeout"],max(1,self.limits["wall_seconds"]-(time.monotonic()-self.started)))) as r:
            return r.read(), {k:r.headers[k] for k in ("x-request-id","date") if k in r.headers}

    def format_message(self,**kwargs): return kwargs
    def get_template_vars(self,**kwargs): return {}
    def serialize(self):
        return {"info":{"transfer":{"provider":self.provider,"model":MODEL_IDS[self.provider],"arm":self.arm,"limits":self.limits,"usage":self.usage,"events":self.events}}}

    def payload(self,messages):
        if self.provider=="openai":
            items=[]
            for m in messages:
                if m.get("object")=="response": items.extend(m["output"])
                else: items.append({k:v for k,v in m.items() if k!="extra"})
            return {"model":MODEL_IDS[self.provider],"input":items,"tools":[TOOL],"parallel_tool_calls":False,"reasoning":{"effort":"high"},"include":["reasoning.encrypted_content"],"max_output_tokens":self.limits["max_output"],"store":False,"stream":False}
        ds_tool={"type":"function","function":{k:v for k,v in TOOL.items() if k not in ("type","strict")}}
        return {"model":MODEL_IDS[self.provider],"messages":[{k:v for k,v in m.items() if k!="extra"} for m in messages],"tools":[ds_tool],"thinking":{"type":"enabled"},"reasoning_effort":"high","max_tokens":self.limits["max_output"],"stream":False}

    def query(self,messages):
        total=sum(u["total"] for u in self.usage)
        admission={"requests":self.requests,"total_tokens":total,"max_requests":self.limits["requests"],"max_total_tokens":self.limits["provider_tokens"],"elapsed":time.monotonic()-self.started}
        self.events.append({"admission":admission})
        if self.requests>=self.limits["requests"]: stop("REQUEST_CAP")
        if total>=self.limits["provider_tokens"]: stop("TOKEN_CAP")
        if admission["elapsed"]>=self.limits["wall_seconds"]: stop("WALL_CAP")
        payload=self.payload(messages)
        if len(encoded(payload))>self.limits["request_bytes"]: stop("REQUEST_BYTE_CAP")
        self.requests+=1; ordinal=self.requests; prefix=self.archive/f"request-{ordinal:03d}"
        save(str(prefix)+".json",payload)
        save(str(prefix)+"-sent.json",{"time_unix":time.time(),"endpoint":ENDPOINTS[self.provider]})
        try:
            raw,headers=self.transport(payload)
        except urllib.error.HTTPError as exc:
            save(str(prefix)+"-http-error.bin",exc.read())
            save(str(prefix)+"-transport.json",{"status":"HTTP_ERROR","code":exc.code})
            stop("INFRA_PROVIDER_HTTP_ERROR")
        except Exception as exc:
            # Do not serialize exception text: arbitrary transports can include
            # authenticated URLs or headers in their exception representation.
            save(str(prefix)+"-transport.json",{"status":"UNKNOWN_RESPONSE","exception_type":type(exc).__name__})
            stop("INFRA_PROVIDER_RESPONSE_UNKNOWN")
        save(str(prefix)+"-response.json",raw)
        save(str(prefix)+"-metadata.json",headers)
        try:
            r=json.loads(raw); u=r["usage"]
            ki,ko=("input_tokens","output_tokens") if self.provider=="openai" else ("prompt_tokens","completion_tokens")
            usage={"input":u[ki],"output":u[ko],"total":u["total_tokens"],"cached":u.get("input_tokens_details",{}).get("cached_tokens") if self.provider=="openai" else u.get("prompt_cache_hit_tokens"),"response_id":r.get("id"),"model":r.get("model")}
            assert all(type(usage[k]) is int and usage[k]>=0 for k in ("input","output","total"))
            assert usage["input"]+usage["output"]==usage["total"]
            self.usage.append(usage)
            if r.get("model") != MODEL_IDS[self.provider]: stop("INFRA_MODEL_ID_DRIFT")
            if self.provider=="openai":
                if r.get("status")!="completed": stop("INCOMPLETE_RESPONSE")
                outputs=r["output"]
                message=copy.deepcopy(r)
            else:
                choice=r["choices"][0]
                if choice["finish_reason"] not in ("tool_calls","stop"): stop("INCOMPLETE_RESPONSE")
                message=choice["message"]
                outputs=[{"type":"function_call","name":t["function"]["name"],"arguments":t["function"]["arguments"],"call_id":t["id"]} for t in message.get("tool_calls",[])]
        except InterruptAgentFlow: raise
        except Exception:
            stop("INFRA_RESPONSE_OR_USAGE_INVALID")
        if not any(o.get("type")=="function_call" for o in outputs): stop("MODEL_STOP")
        try:
            actions=parse_toolcall_actions_response(outputs,format_error_template=self.config["format_error_template"],template_kwargs={"finish_reason":"tool_calls"})
            for a in actions:
                if not isinstance(a.get("command"),str):
                    raise FormatError({"role":"user","content":"Tool call error: command must be a string","extra":{"interrupt_type":"FormatError"}})
        except FormatError as exc:
            self.events.append({"invalid_call_request":ordinal})
            if self.provider == "deepseek":
                for item in exc.messages:
                    if isinstance(item.get("content"),list):
                        item["content"]="\n".join(part.get("text","") for part in item["content"])
                        item.pop("type",None)
            raise
        ids=[a.get("tool_call_id") for a in actions]
        if any(not i or i in self.seen for i in ids) or len(set(ids))!=len(ids): stop("DUPLICATE_OR_MISSING_CALL_ID")
        self.seen.update(ids)
        message["extra"]={"actions":actions,"request_ordinal":ordinal,"cost":0.0}
        return message

    def format_observation_messages(self,message,outputs,template_vars=None):
        results=[]
        for index,(action,output) in enumerate(zip(message["extra"]["actions"],outputs)):
            content,atoms=render(output,self.config["observation_template"],self.arm)
            save(self.archive/f"observation-{self.requests:03d}-{index:02d}.json",{"action":action,"raw":output,"rendered":content,"canonical":atoms,"canonical_sha256":hashlib.sha256(encoded(atoms)).hexdigest()})
            if self.provider=="openai": results.append({"type":"function_call_output","call_id":action["tool_call_id"],"output":content})
            else: results.append({"role":"tool","tool_call_id":action["tool_call_id"],"content":content})
        return results

class AuditedDockerEnvironment(DockerEnvironment):
    def __init__(self,*,archive,limits=None,**kwargs):
        self.archive=Path(archive); self.archive.mkdir(parents=True,exist_ok=True)
        self.limits=dict(LIMITS if limits is None else limits); self.actions=[]; self.started=time.monotonic(); self.seen=set()
        super().__init__(**kwargs)

    def execute(self,action,cwd="",*,timeout=None):
        if len(self.actions)>=self.limits["tools"]: stop("TOOL_CAP")
        remaining=self.limits["wall_seconds"]-(time.monotonic()-self.started)
        if remaining<=0: stop("WALL_CAP")
        call_id=action.get("tool_call_id")
        if call_id and call_id in self.seen: stop("DUPLICATE_CALL_ID")
        if call_id: self.seen.add(call_id)
        ordinal=len(self.actions)+1
        save(self.archive/f"action-{ordinal:03d}-intent.json",{"action":action,"time_unix":time.time()})
        started=time.monotonic()
        record={"ordinal":ordinal,"action":action,"time_unix":time.time()}
        self.actions.append(record)
        try:
            r=super().execute(action,cwd,timeout=max(1,min(timeout or self.limits["command_timeout"],remaining)))
            record.update({"result":r,"elapsed":time.monotonic()-started})
            save(self.archive/f"action-{ordinal:03d}-result.json",record)
            return r
        except Submitted as exc:
            record.update({"submitted":True,"submission":exc.messages[0].get("extra",{}).get("submission",""),"elapsed":time.monotonic()-started})
            save(self.archive/f"action-{ordinal:03d}-result.json",record)
            raise
        except Exception as exc:
            save(self.archive/f"action-{ordinal:03d}-unknown.json",{"exception_type":type(exc).__name__})
            raise
