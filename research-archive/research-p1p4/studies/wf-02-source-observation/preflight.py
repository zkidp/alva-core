"""No model requests: real sandbox baseline and acceptance branch checks."""
import argparse
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
from sandbox import Sandbox
import evaluation


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--core', required=True)
    ap.add_argument('--binary', required=True)
    args = ap.parse_args()
    here, core = Path(__file__).resolve().parent, Path(args.core)
    with tempfile.TemporaryDirectory(prefix='wf02-preflight-', dir='/root') as temp:
        root = Path(temp)
        project, trusted = root/'source', root/'trusted'
        shutil.copytree(core/'examples/build_system', project, ignore=shutil.ignore_patterns('__pycache__','out','alva-air'))
        trusted.mkdir()
        for name in ('build_cases.py','config_cases.py'):
            shutil.copyfile(project/'tests'/name,trusted/name)
        shutil.copyfile(here/'acceptance.py',trusted/'acceptance.py')
        isolation=Sandbox(project,args.binary,[root/'build',root/'final'],trusted,root/'cargo')
        hidden=root/'not-provisioned-secret'
        hidden.write_text('ISOLATION_FIXTURE_NOT_A_CREDENTIAL')
        r=evaluation.execute(isolation.wrap(['/usr/bin/test','!', '-e',str(hidden)]))
        assert r['returncode']==0,r
        baseline={}
        for task in ('W02-1','W02-2','W02-3'):
            r=evaluation.evaluate(args.binary,project,root/'final',task,trusted,isolation.wrap)
            assert r['status']=='FAIL',r
            assert r['tests']['task']['status']=='FAIL',r
            assert r['tests']['B1_B11']['status']=='PASS',r
            assert r['tests']['C1_C11']['status']=='PASS',r
            baseline[task]={'status':r['status'],'task':r['tests']['task'],
                            'B1_B11':'PASS','C1_C11':'PASS'}
        print(json.dumps({'sandbox_unprovisioned_path_inaccessible':True,'baseline':baseline,
                          'independent_model_requests':0},ensure_ascii=False))


if __name__=='__main__':main()
