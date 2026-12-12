"""Synthetic responses, real pinned agent loop, zero provider/network calls."""
import json
from pathlib import Path
import tempfile
import sys
import types
import unittest
from unittest.mock import patch
import urllib.error
import yaml
from minisweagent.agents.default import DefaultAgent
from minisweagent.exceptions import InterruptAgentFlow, Submitted
from transfer_runtime import ProviderModel, AuditedDockerEnvironment, LIMITS, encoded
from run_transfer import archive_tree, evaluate
import run_transfer

class Environment:
    def __init__(self): self.commands=[]
    def get_template_vars(self): return {}
    def serialize(self): return {}
    def execute(self,a):
        self.commands.append(a['command'])
        if a['command']=='finish': raise Submitted({'role':'exit','content':'','extra':{'exit_status':'Submitted','submission':''}})
        return {'output':'result\n','returncode':1 if a['command']=='fail' else 0,'exception_info':''}

def response(command='echo ok',call_id='c1',status='completed',total=10,provider='openai'):
    call={'type':'function_call','name':'bash','call_id':call_id,'arguments':json.dumps({'command':command})}
    if provider=='openai':
        return {'object':'response','id':'r1','model':'gpt-5.6-luna','status':status,'output':[call], 'usage':{'input_tokens':total-2,'output_tokens':2,'total_tokens':total}}
    return {'id':'r1','model':'deepseek-flash','choices':[{'finish_reason':'tool_calls','message':{'role':'assistant','content':'','reasoning_content':'synthetic transport fixture','tool_calls':[{'id':call_id,'type':'function','function':{'name':'bash','arguments':call['arguments']}}]}}], 'usage':{'prompt_tokens':total-2,'completion_tokens':2,'total_tokens':total,'prompt_cache_hit_tokens':0}}

class RuntimeTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory(); self.addCleanup(self.tmp.cleanup); self.root=Path(self.tmp.name)
        self.config={'observation_template':'<returncode>{{output.returncode}}</returncode>\n<output>\n{{output.output}}</output>', 'format_error_template':'{{error}}'}
    def model(self,rs,arm='Normal',provider='openai',limits=None):
        pending=iter(rs)
        def transport(p): return encoded(next(pending)),{'x-request-id':'synthetic'}
        return ProviderModel(provider,arm,self.config,self.root/'provider',limits,transport)
    def agent(self,m,e):
        return DefaultAgent(m,e,system_template='test',instance_template='{{task}}',step_limit=4,cost_limit=0,output_path=self.root/'trajectory.json')
    def test_clean_finish_and_archive_roundtrip(self):
        m=self.model([response(),response('finish','c2')]); e=Environment()
        self.assertEqual(self.agent(m,e).run('synthetic')['exit_status'],'Submitted')
        self.assertEqual(len(e.commands),2)
        manifest=archive_tree(self.root/'provider',self.root/'nas')
        self.assertGreater(manifest['files'],3)
    def test_token_cap_drains_complete_response(self):
        limits={**LIMITS,'provider_tokens':10}
        m=self.model([response(total=12)],limits=limits); e=Environment()
        self.assertEqual(self.agent(m,e).run('synthetic')['exit_status'],'TOKEN_CAP')
        self.assertEqual(e.commands,['echo ok']); self.assertEqual(sum(u['total'] for u in m.usage),12)
    def test_request_cap(self):
        m=self.model([response()],limits={**LIMITS,'requests':1}); e=Environment()
        self.assertEqual(self.agent(m,e).run()['exit_status'],'REQUEST_CAP'); self.assertEqual(len(e.commands),1)
    def test_incomplete_does_not_dispatch(self):
        m=self.model([response(status='incomplete')]); e=Environment()
        self.assertEqual(self.agent(m,e).run()['exit_status'],'INCOMPLETE_RESPONSE'); self.assertFalse(e.commands)
    def test_duplicate_does_not_dispatch_twice(self):
        m=self.model([response(),response()]); e=Environment()
        self.assertEqual(self.agent(m,e).run()['exit_status'],'DUPLICATE_OR_MISSING_CALL_ID'); self.assertEqual(len(e.commands),1)
    def test_tool_failure_delivered(self):
        m=self.model([response('fail'),response('finish','c2')],arm='Compact'); e=Environment(); self.agent(m,e).run()
        request=json.loads((self.root/'provider/request-002.json').read_text())
        outputs=[i for i in request['input'] if i.get('type')=='function_call_output']
        self.assertEqual(json.loads(outputs[0]['output'])['returncode'],'1')
    def test_deepseek_reasoning_roundtrip(self):
        m=self.model([response(provider='deepseek'),response('finish','c2',provider='deepseek')],provider='deepseek'); e=Environment(); self.agent(m,e).run()
        p=json.loads((self.root/'provider/request-002.json').read_text())
        self.assertEqual(p['thinking'],{'type':'enabled'})
        self.assertTrue(any(x.get('reasoning_content') for x in p['messages']))
    def test_provider_error_no_retry(self):
        def fail(p): raise ConnectionError('synthetic')
        m=ProviderModel('openai','Normal',self.config,self.root/'provider',transport=fail); e=Environment()
        self.assertEqual(self.agent(m,e).run()['exit_status'],'INFRA_PROVIDER_RESPONSE_UNKNOWN'); self.assertEqual(m.requests,1)
    def test_missing_usage_fail_closed(self):
        r=response(); del r['usage']; m=self.model([r]); e=Environment()
        self.assertEqual(self.agent(m,e).run()['exit_status'],'INFRA_RESPONSE_OR_USAGE_INVALID'); self.assertFalse(e.commands)
    def test_model_stop(self):
        r=response(); r['output']=[]; m=self.model([r]); e=Environment()
        self.assertEqual(self.agent(m,e).run()['exit_status'],'MODEL_STOP'); self.assertFalse(e.commands)
    def test_wall_gate(self):
        m=self.model([],limits={**LIMITS,'wall_seconds':0}); e=Environment()
        self.assertEqual(self.agent(m,e).run()['exit_status'],'WALL_CAP'); self.assertEqual(m.requests,0)
    def test_evaluator_failure(self):
        import subprocess
        with patch('run_transfer.command',return_value=subprocess.CompletedProcess([],1,b'',b'error')):
            r=evaluate(self.root/'eval','dataset.json','x','bad patch','unit')
            self.assertEqual(r['status'],'INFRA_EVALUATOR_FAILURE')
    def test_real_environment_tool_gate_before_dispatch(self):
        with patch.object(AuditedDockerEnvironment,'_start_container',lambda s:None):
            e=AuditedDockerEnvironment(image='unused',archive=self.root/'actions',limits={**LIMITS,'tools':0})
            with self.assertRaises(InterruptAgentFlow): e.execute({'command':'must not execute'})
    def resume_fixture(self,state='TERMINAL',tamper=False):
        slots=[{'slot_id':'formal-001','phase':'FORMAL'},{'slot_id':'formal-002','phase':'FORMAL'}]
        settings={'local_root':str(self.root/'local'),'nas_root':str(self.root/'nas'),'docker_root':str(self.root)}
        prior=self.root/'local/formal-001';prior.mkdir(parents=True)
        (prior/'RESULT.json').write_text(json.dumps({'slot':slots[0],'status':state}))
        archive_tree(prior,self.root/'nas/formal-001')
        if tamper:(self.root/'nas/formal-001/RESULT.json').write_text('{}')
        schedule=self.root/'schedule.json';schedule.write_text(json.dumps(slots))
        setting=self.root/'settings.json';setting.write_text(json.dumps(settings))
        return slots,['run_transfer','--schedule',str(schedule),'--settings',str(setting)]
    def test_resume_skips_verified_terminal_without_rerun(self):
        slots,argv=self.resume_fixture()
        fake_fcntl=types.SimpleNamespace(flock=lambda *a:None,LOCK_EX=2,LOCK_NB=4)
        with patch.object(sys,'argv',argv),patch.dict(sys.modules,{'fcntl':fake_fcntl}),patch('formal_gate.validate_freeze'),patch('run_transfer.run_slot',return_value={'status':'TERMINAL'}) as run,patch('run_transfer.shutil.disk_usage',return_value=types.SimpleNamespace(free=100*1024**3)):
            self.assertEqual(run_transfer.main(),0)
            self.assertEqual(run.call_count,1);self.assertEqual(run.call_args.args[0],slots[1])
    def test_resume_rejects_tampered_archive(self):
        slots,argv=self.resume_fixture(tamper=True)
        fake_fcntl=types.SimpleNamespace(flock=lambda *a:None,LOCK_EX=2,LOCK_NB=4)
        with patch.object(sys,'argv',argv),patch.dict(sys.modules,{'fcntl':fake_fcntl}),patch('formal_gate.validate_freeze'),patch('run_transfer.run_slot') as run:
            with self.assertRaisesRegex(RuntimeError,'PRIOR_ARCHIVE_INTEGRITY_FAILURE'):run_transfer.main()
            self.assertFalse(run.called)
    def test_resume_does_not_retry_infrastructure_slot(self):
        slots,argv=self.resume_fixture(state='INFRA_INVALID')
        fake_fcntl=types.SimpleNamespace(flock=lambda *a:None,LOCK_EX=2,LOCK_NB=4)
        with patch.object(sys,'argv',argv),patch.dict(sys.modules,{'fcntl':fake_fcntl}),patch('formal_gate.validate_freeze'),patch('run_transfer.run_slot') as run:
            with self.assertRaisesRegex(RuntimeError,'PRIOR_INFRA_SLOT_REQUIRES_ADDITIVE_REVIEW'):run_transfer.main()
            self.assertFalse(run.called)

if __name__=='__main__': unittest.main()
