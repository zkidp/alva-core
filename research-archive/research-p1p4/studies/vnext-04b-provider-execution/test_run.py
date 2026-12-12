import copy
import json
import tempfile
import time
import unittest
from pathlib import Path
from types import SimpleNamespace
from run import BUDGET,continuation,execute_loop,usage_of,tool_arguments


FIRST={'model':'gpt-5.6-luna','reasoning_effort':'high','parallel_tool_calls':False,
       'max_completion_tokens':8192,'messages':[{'role':'user','content':'frozen unit fixture'}],
       'tools':[{'type':'function','function':{'name':'commit_transaction','parameters':{'type':'object','properties':{},'additionalProperties':False}}}]}


class FakeEpisode:
    def __init__(self):
        self.first_request=copy.deepcopy(FIRST);self.started=time.monotonic()
        self.usage={'provider_requests':0,'tool_calls':0,'total_tokens':0,'output_tokens':0}
        self.committed=False;self.agent=SimpleNamespace(history=[]);self.loop=SimpleNamespace(conversation=[])
    def budget_available(self,for_new_request=False):
        return not self.committed and self.usage['provider_requests'] < (32 if for_new_request else 33) and self.usage['tool_calls']<128
    def record_provider_usage(self,total,output):
        self.usage['provider_requests']+=1;self.usage['total_tokens']+=total;self.usage['output_tokens']+=output
    def dispatch(self,name,args):
        self.usage['tool_calls']+=1
        if name=='commit_transaction':self.committed=True
        return {'ok':True}


def successful(calls=True):
    message={'role':'assistant','content':None}
    if calls:message['tool_calls']=[{'id':'c1','type':'function','function':{'name':'commit_transaction','arguments':'{}'}}]
    return {'id':'response1','model':'gpt-5.6-luna','choices':[{'message':message,'finish_reason':'tool_calls' if calls else 'stop'}],
            'usage':{'prompt_tokens':10,'completion_tokens':5,'total_tokens':15}}


class FakeProvider:
    def __init__(self,value,status=200):self.value=value;self.status=status;self.bodies=[]
    def request(self,body,folder,ordinal,timeout):
        self.bodies.append(body)
        return self.value,{'http_status':self.status,'transport_exception_type':None,'usage':usage_of(self.value)}


class TransportTests(unittest.TestCase):
    def execute(self,provider):
        with tempfile.TemporaryDirectory() as temp:
            body=json.dumps(FIRST,indent=3).encode()+b'\n'
            episode=FakeEpisode()
            result=execute_loop(episode,body,provider,Path(temp))
            self.assertEqual(provider.bodies[0],body)
            return result
    def test_first_bytes_and_commit(self):
        p=FakeProvider(successful());r=self.execute(p)
        self.assertEqual(r['terminal'],'COMMITTED');self.assertEqual(len(p.bodies),1)
    def test_http_failure_no_retry_unknown_not_zero(self):
        p=FakeProvider({'error':{'message':'fixture'}},400);r=self.execute(p)
        self.assertEqual(r['terminal'],'PROVIDER_TRANSPORT_TERMINATED')
        self.assertEqual(len(p.bodies),1);self.assertIsNone(r['usage']['total_tokens'])
        self.assertEqual(r['usage']['provider_requests'],1)
    def test_missing_usage_fail_closed(self):
        value=successful();value.pop('usage');r=self.execute(FakeProvider(value))
        self.assertEqual(r['terminal'],'UNKNOWN_USAGE_FAIL_CLOSED');self.assertFalse(r['committed'])
    def test_model_stop_not_commit(self):
        r=self.execute(FakeProvider(successful(False)))
        self.assertEqual(r['terminal'],'MODEL_STOPPED_WITHOUT_COMMIT');self.assertFalse(r['committed'])
    def test_unknown_model_not_substituted(self):
        value=successful();value['model']='different';r=self.execute(FakeProvider(value))
        self.assertEqual(r['terminal'],'PROVIDER_RESPONSE_CONTRACT')
    def test_usage_sum_must_reconcile(self):
        self.assertIsNone(usage_of({'usage':{'prompt_tokens':3,'completion_tokens':4,'total_tokens':8}}))
    def test_usage_bool_not_integer(self):
        self.assertIsNone(usage_of({'usage':{'prompt_tokens':True,'completion_tokens':0,'total_tokens':1}}))
    def test_caps_and_parameters(self):
        body=json.loads(continuation(FIRST,[],{'output_tokens':32700,'total_tokens':119980}))
        self.assertEqual(body['max_completion_tokens'],20)
        self.assertEqual(body['reasoning_effort'],'high');self.assertFalse(body['parallel_tool_calls'])
        self.assertEqual(FIRST['max_completion_tokens'],8192)
    def test_arguments_not_repaired(self):
        schema={'x':{'properties':{'a':{'type':'string'}},'required':['a']}}
        _,args,error=tool_arguments({'function':{'name':'x','arguments':'{"a":3}'}},schema)
        self.assertEqual(error,'HOST_INVALID_TOOL_ARGUMENTS');self.assertEqual(args,{'a':3})


if __name__=='__main__':unittest.main()
