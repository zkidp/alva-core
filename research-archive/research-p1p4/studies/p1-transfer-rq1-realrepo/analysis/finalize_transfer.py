"""One-time post-closure unblinding from all 96 hash-verified NAS archives."""
import hashlib
import json
from pathlib import Path
from analyze_transfer import analyze
from formal_gate import validate_freeze
from transfer_runtime import save

ROOT=Path(__file__).resolve().parents[1]
def sha(path): return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    schedule_path=ROOT/'protocol/EXECUTION-SCHEDULE.json'; settings_path=ROOT/'protocol/FORMAL-SETTINGS.json'
    validate_freeze(schedule_path,settings_path)
    schedule=json.loads(schedule_path.read_text());settings=json.loads(settings_path.read_text())
    roots=[Path(settings['nas_root'])/s['slot_id'] for s in schedule]
    # Complete this outcome-blind pass before opening even the first RESULT.
    manifests=[]
    for root in roots:
        manifest=root/'ARCHIVE-MANIFEST.json'
        if not manifest.exists(): raise RuntimeError('ALL_96_IMMUTABLE_ARCHIVES_REQUIRED')
        files=json.loads(manifest.read_text())
        if not any(f['path']=='RESULT.json' for f in files): raise RuntimeError('TERMINAL_RESULT_MISSING')
        for item in files:
            path=root/item['path']
            if not path.is_file() or path.stat().st_size!=item['bytes'] or sha(path)!=item['sha256']:
                raise RuntimeError('ARCHIVE_INTEGRITY_FAILURE')
        manifests.append({'slot_id':root.name,'sha256':sha(manifest),'files':len(files),'bytes':sum(x['bytes'] for x in files),'evaluator_files':[x for x in files if x['path'].startswith('evaluator/')]})
    rows=[]
    for s,root in zip(schedule,roots):
        r=json.loads((root/'RESULT.json').read_text())
        if r['slot']!=s or r['status'] not in ('TERMINAL','INFRA_INVALID'): raise RuntimeError('SLOT_IDENTITY_OR_DISPOSITION_INVALID')
        # Reconcile every reported usage row with independently read raw bytes.
        usage=[]
        for response in sorted((root/'provider').glob('request-???-response.json')):
            v=json.loads(response.read_text());u=v.get('usage')
            if not u: continue
            ik,ok=('input_tokens','output_tokens') if s['provider']=='openai' else ('prompt_tokens','completion_tokens')
            usage.append((u.get(ik),u.get(ok),u.get('total_tokens')))
        reported=[(u['input'],u['output'],u['total']) for u in r.get('usage',[])]
        if reported!=usage: raise RuntimeError('RAW_USAGE_RECONCILIATION_FAILURE')
        rows.append(r)
    output=analyze(rows)
    out=ROOT/'results'
    bindings={
        'SLOT-RESULTS.json':rows,
        'TASK-LEVEL-RESULTS.json':output['task_results'],
        'MODEL-LEVEL-RESULTS.json':output['provider_accounting'],
        'REPO-LEVEL-RESULTS.json':output['repo_results'],
        'CORRECTNESS-RESULTS.json':{'tasks':output['task_results'],'pairs':output['pair_transitions'],'uncertainty':output['correctness_uncertainty']},
        'TOKEN-ECONOMY-RESULTS.json':{'models':output['model_token_results'],'task_model_pairs':output['token_pairs'],'task_cross_model':output['task_cross_model_log_ratios'],'uncertainty':output['cross_model_log_ratio_uncertainty']},
        'SAFETY-RESULTS.json':output['safety'],
        'CHURN-RESULTS.json':[{k:r.get(k) for k in ('slot','churn','patch_bytes','tool_actions','generation_requests','wall_seconds')} for r in rows],
        'COST-RESULTS.json':{'provider_accounting':output['provider_accounting'],'dollar_comparison':'NOT_PLANNED','provider_token_units_not_pooled':True},
        'ANALYSIS.json':output,
    }
    # Raw event/admission entries and response IDs stay private. Public per-slot
    # results contain derived outcomes/counters, not transcript content.
    bindings['SLOT-RESULTS.json']=[{k:v for k,v in r.items() if k not in ('events','usage')} | {'usage':[{k:v for k,v in u.items() if k not in ('response_id',)} for u in r.get('usage',[])]} for r in rows]
    for name,value in bindings.items(): save(out/name,value)
    save(ROOT/'artifact/RAW-ARCHIVE-MANIFEST.json',manifests)
    save(ROOT/'artifact/EVALUATOR-MANIFEST.json',[{'slot_id':m['slot_id'],'files':m['evaluator_files']} for m in manifests])
    validation={'status':'PASS','scheduled':96,'archives_verified':96,'raw_usage_reconciled':True,'all_closed_before_unblind':True,'scientific_accounting':output['accounting'],'no_replacement':True,'core_modified':False,'paper1_modified':False,'historical_evidence_modified':False}
    save(ROOT/'FINAL-VALIDATION.json',validation)
    print(json.dumps(validation))

if __name__=='__main__':main()
