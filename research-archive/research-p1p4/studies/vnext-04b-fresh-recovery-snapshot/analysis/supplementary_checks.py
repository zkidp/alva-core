"""Additive host policy checks and an explicitly retained compiler caveat."""
import argparse
import sys
import tempfile
from pathlib import Path
sys.dont_write_bytecode=True
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from harness import *
from session import Episode
from analysis.evaluator import evaluate


def main():
    p=argparse.ArgumentParser();p.add_argument('--core',type=Path,required=True)
    p.add_argument('--private',type=Path,required=True);p.add_argument('--universe',type=Path,required=True)
    args=p.parse_args();core=args.core.resolve();root=args.private.resolve()
    tasks={t['task_id']:t for t in read(args.universe)}
    signature=[]
    for family in ('F3','F4'):
        for i in range(1,9):
            cid=f'{family}-{i:02d}-A_THEN_B'
            c=read(root/'cases'/cid/'snapshot.json')['native_response']['result']
            changed=c['concurrent_change_summary']['changed_targets']
            matches=[d for d in changed if d['after'] and 'mode' in (d['after'].get('signature') or '')]
            assert matches and any('signature_changed' in d['change'] for d in matches),matches
            signature.append({'case_id':cid,'native_signature_fact_present':True})
    with tempfile.TemporaryDirectory(prefix='alva04b-extra-') as temp:
        folder=root/'cases/F1-01-A_THEN_B'
        episode=Episode(core,folder,Path(temp)/'budget','M+Csnap',files(folder))
        try:
            episode.usage['provider_requests']=32
            assert not episode.budget_available(for_new_request=True)
            assert episode.dispatch('inspect_project',{})['ok']
            before=authority(episode.scratch)
            episode.usage['tool_calls']=128
            assert episode.dispatch('create_literal',{'type':'i64','value':'888'})['error_code']=='HOST_BUDGET_OR_EPISODE_STOP'
            assert authority(episode.scratch)==before
            try:episode.complete_from_host_verifier('PASSED')
            except ValueError:pass
            else:raise AssertionError('uncommitted state accepted verifier completion')
            budget={'last_request_actions_allowed':True,'next_request_blocked':True,
                    'tool_budget_stops_before_mutation':True,'uncommitted_verification_rejected':True}
        finally:episode.close()
        # Preserve the preflight observation rather than claiming all malformed
        # programs are rejected by project check. This is not a core change.
        scratch=Path(temp)/'return-type-probe'
        import shutil
        shutil.copytree(folder/'reference-project',scratch)
        binary=core/'alva/target/release/alva.exe';a=Agent(binary,'04b-return-type-caveat')
        try:
            a.ok('begin_transaction',project=str(scratch/'alva.toml'))
            target=tasks['F1-01']['final_evaluator'][1]['functions'][0]['name']
            fn=a.ok('inspect_entity',entity=target)
            block=a.ok('inspect_entity',entity=fn['slots']['body'][0])
            wrong=a.ok('create_literal',type='string',value='return-type-caveat')['revision']
            a.ok('replace_expression',parent=block['revision'],child=wrong,position='step')
            response=a.call('commit_transaction')
            assert response['ok'],response
            verdict=evaluate(binary,scratch,graph(binary,scratch),tasks['F1-01']['final_evaluator'])
            assert verdict['compiler']['exit_code']==0 and not verdict['joint_correctness']
            caveat={'native_commit_accepted':True,'project_check_accepted':True,'independent_evaluator_rejected':True,
                    'scope':'single return-type-mismatch diagnostic fixture, NOT a population task or arm outcome',
                    'transcript':a.history,'evaluator':verdict}
        finally:a.close()
    save(root/'supplementary-validation.json',{'signature_facts':signature,'budget_policy':budget,
                                              'compiler_caveat':caveat,'model_calls_executed':0})
    print('PASS: 16 signature facts, budget boundaries, retained compiler/evaluator distinction')


if __name__=='__main__':main()
