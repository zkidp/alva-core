"""Frozen Responses request and model-visible surface for CAL3."""
from __future__ import annotations
import copy
from contract_engine import canonical,sha,tree_hash
MODEL='gpt-5.6-luna';MAX_OUTPUT=16384
SYSTEM="""You are repairing one ALVA project. Source files are authoritative. Use only the supplied ordinary coding tools. Inspect the current revision, edit source text, run public checks and the public behavioral verifier, then finish. Preserve stated regression behavior. You have no shell, internet, semantic navigation, semantic mutation, transaction API, hidden tests, reference solution, prior session, or other run output. Tool errors and failed checks are ordinary evidence. Hidden scoring runs only after you finish."""
TOOLS=[
 {'type':'function','name':'revision','description':'Return the authoritative source-tree revision.','parameters':{'type':'object','properties':{},'additionalProperties':False},'strict':True},
 {'type':'function','name':'read','description':'Read a model-visible source file at the current revision with bounded line paging.','parameters':{'type':'object','properties':{'revision':{'type':'string'},'path':{'type':'string'},'start_line':{'type':['integer','null'],'minimum':1},'line_count':{'type':['integer','null'],'minimum':1,'maximum':100}},'required':['revision','path','start_line','line_count'],'additionalProperties':False},'strict':True},
 {'type':'function','name':'search','description':'Literal search across model-visible ALVA source files.','parameters':{'type':'object','properties':{'revision':{'type':'string'},'query':{'type':'string','minLength':1}},'required':['revision','query'],'additionalProperties':False},'strict':True},
 {'type':'function','name':'edit_exact','description':'Ordinary exact source-text replacement bound to the current revision.','parameters':{'type':'object','properties':{'revision':{'type':'string'},'path':{'type':'string'},'old':{'type':'string'},'new':{'type':'string'}},'required':['revision','path','old','new'],'additionalProperties':False},'strict':True},
 {'type':'function','name':'check','description':'Run the frozen public ALVA project check on the current revision.','parameters':{'type':'object','properties':{'revision':{'type':'string'}},'required':['revision'],'additionalProperties':False},'strict':True},
 {'type':'function','name':'public_verifier','description':'Run only the frozen public behavioral cases on the current revision.','parameters':{'type':'object','properties':{'revision':{'type':'string'}},'required':['revision'],'additionalProperties':False},'strict':True},
 {'type':'function','name':'finish','description':'Terminate the session; independent hidden scoring follows.','parameters':{'type':'object','properties':{'summary':{'type':'string','maxLength':1000}},'required':['summary'],'additionalProperties':False},'strict':True}]
def task_envelope(package):return {'schema':'alva.conf.cal3.task-envelope.v1','task':package['public_task'],'initial_source_tree':package['initial_source_tree'],'revision':tree_hash(package['initial_source_tree'])}
def build(package,history=(),support=None):
    items=[{'role':'user','content':[{'type':'input_text','text':canonical(task_envelope(package)).decode()}]}] if not history else copy.deepcopy(list(history))
    if support is not None:items.append({'role':'developer','content':[{'type':'input_text','text':'ADDITIVE_SUPPORT '+canonical(support).decode()}]})
    return {'model':MODEL,'reasoning':{'effort':'high'},'instructions':SYSTEM,'input':items,'tools':copy.deepcopy(TOOLS),'tool_choice':'auto','parallel_tool_calls':False,'max_output_tokens':MAX_OUTPUT,'truncation':'disabled','store':False}
def visible_hash(package):return sha(canonical(build(package)))
def counter_body(request):return {k:copy.deepcopy(request[k]) for k in ('model','reasoning','instructions','input','tools','tool_choice','parallel_tool_calls','truncation')}
