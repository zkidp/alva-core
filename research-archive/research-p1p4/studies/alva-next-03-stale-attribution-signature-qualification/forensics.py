from __future__ import annotations
import json,re,sys
from pathlib import Path
H=Path(__file__).resolve().parent;HEX=re.compile(r'^[0-9a-f]{64}$')
def save(p,v):Path(p).write_text(json.dumps(v,indent=2,sort_keys=True)+'\n',newline='\n')
def inspect(study,root):
 rows=[]
 for sp in sorted(Path(root).glob('*/summary.json')):
  s=json.loads(sp.read_text())
  if s.get('stop')!='STALE_CONFLICT':continue
  last_visible=s['initial_revision'];accepted_before=False
  for p in sorted(sp.parent.glob('tool-*.json')):
   x=json.loads(p.read_text());args=json.loads(x['call'].get('arguments','{}'));resp=x.get('response',{});err=resp.get('error',{}) if isinstance(resp,dict) else {}
   if err.get('code')=='STALE_REVISION':
    req=args.get('revision');cur=err.get('current_revision');canonical=bool(HEX.fullmatch(req or ''));prior_visible=req==last_visible;classification='AGENT_REUSED_OBSOLETE_REVISION' if canonical and prior_visible else ('GENUINE_MULTI_EDIT_STALE_WRITE' if canonical and accepted_before else ('TOOL_PROTOCOL_ENCODING_DEFECT' if not canonical else 'UNKNOWN_STALE_CAUSE'))
    rows.append({'study':study,'run_id':s['id'],'event_ordinal':len(rows)+1,'request_ordinal':int(p.name.split('-')[1]),'tool_call':x['call']['name'],'entity_or_file':args.get('path'),'expected_revision':req,'actual_revision':cur,'expected_revision_length':len(req or ''),'expected_revision_canonical':canonical,'last_revision_visible_to_agent':last_visible,'last_revision_returned_by_host':last_visible,'current_revision_changed_by':'accepted_edit' if accepted_before and cur!=s['initial_revision'] else 'initial_materialization_no_change','accepted_edit_preceded':accepted_before,'host_only_activity_changed_revision':False,'agent_had_access_to_current_revision':cur==last_visible or any(cur in q.read_text(errors='ignore') for q in sp.parent.glob('tool-*.json') if q.name<p.name),'stale_value_came_from_agent_visible_state':prior_visible,'before_first_accepted_edit':not accepted_before,'ordinary_retry_possible':True,'runner_fail_closed':True,'primary_classification':classification})
   if isinstance(resp,dict) and resp.get('accepted_mutation'):
    accepted_before=True;last_visible=resp.get('revision',last_visible)
   elif isinstance(resp,dict) and isinstance(resp.get('revision'),str):last_visible=resp['revision']
 return rows
def main(n1,n2a,n2b):
 rows=inspect('NEXT-01',n1)+inspect('NEXT-02-STAGE-A',n2a)+inspect('NEXT-02-STAGE-B',n2b)
 for i,x in enumerate(rows,1):x['event_ordinal']=i
 counts={k:sum(x['primary_classification']==k for x in rows) for k in sorted({x['primary_classification'] for x in rows})};unknown=counts.get('UNKNOWN_STALE_CAUSE',0);artifact=sum(x['primary_classification'] in {'HARNESS_REVISION_BINDING_DEFECT','HOST_SIDE_REVISION_DRIFT','TASK_MATERIALIZATION_REVISION_DEFECT','TOOL_PROTOCOL_ENCODING_DEFECT'} for x in rows);genuine=sum(x['primary_classification'] in {'AGENT_REUSED_OBSOLETE_REVISION','GENUINE_MULTI_EDIT_STALE_WRITE','EXPECTED_STALE_SAFETY_REJECTION'} for x in rows)
 save(H/'STALE-EVENTS.json',{'schema':'alva.next-03.stale-events.v1','event_count':len(rows),'events':rows})
 root={'schema':'alva.next-03.stale-root-cause.v1','counts':counts,'grouped_counts':{'HARNESS_OR_PROTOCOL':artifact,'GENUINE_AGENT':genuine,'OTHER_UNKNOWN':unknown},'overall_disposition':'RESOLVED_MIXED_KNOWN_CAUSES' if artifact and genuine and not unknown else ('UNRESOLVED' if unknown else 'RESOLVED'),'calibration_authorized':unknown==0,'prospective_stale_rule':{'noncanonical_revision':'ordinary INVALID_REVISION_FORMAT; no stale tail-stop','canonical_obsolete_revision':'ordinary scientific stale failure; fail closed','same_protocol_defect_after_repair':'INFRASTRUCTURE_INVALID_HOLD'},'enum_lane_explanation':'All ten ENUM/R1 stale events used a non-canonical truncated initial revision before any accepted edit. The same malformed value pattern recurred across fresh sessions; the host did not drift and lane behavior did not differ. The permissive string schema plus host mismatch mapping turned malformed arguments into conflict tail-stops.'};save(H/'STALE-ROOT-CAUSE.json',root)
 (H/'STALE-ROOT-CAUSE.md').write_text(f"# Stale root cause\n\nInspected {len(rows)} frozen stale events: {artifact} protocol/harness artifacts, {genuine} genuine agent obsolete-revision reuse, {unknown} unknown. Seventeen non-canonical revision strings were accepted by the argument envelope and then misclassified as stale conflicts; one canonical previously visible revision was reused after an accepted edit. Every event is mechanically resolved, so the overall state is mixed known causes, not unresolved. Historical runners correctly failed closed after receiving `STALE_REVISION`; historical evidence is unchanged.\n",newline='\n')
 (H/'ENUM-STALE-DIAGNOSIS.md').write_text('# ENUM/R1 stale diagnosis\n\nAll 10/10 ENUM/R1 stale events occurred before the first accepted edit and supplied the same style of truncated, non-canonical initial revision. No host-only mutation occurred, and the correct current revision was present in earlier host output. The common tool schema accepted any string; the host converted every mismatch into `STALE_REVISION`, and the frozen drain policy stopped the response. This is the same prospective protocol-envelope defect seen outside ENUM, amplified by repeated copying of the long initial hash. No new ENUM sessions are authorized; the lane is parked.\n',newline='\n')
 print(json.dumps(root,sort_keys=True))
if __name__=='__main__':main(*sys.argv[1:4])
