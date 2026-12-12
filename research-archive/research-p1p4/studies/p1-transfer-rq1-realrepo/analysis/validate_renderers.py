"""Test against the actual pinned upstream Jinja renderer without model calls."""
import hashlib
import json
from pathlib import Path
import random
import subprocess
import sys
import yaml
from renderers import normal, compact_from_normal, parse_normal, parse_compact, restore_normal

PIN = "04d809ceab9df28f9adaed044884180159172930"
ROOT = Path(__file__).resolve().parents[1]

def main():
    upstream = Path(sys.argv[1])
    assert subprocess.check_output(["git","-C",str(upstream),"rev-parse","HEAD"],text=True).strip()==PIN
    relative = "src/minisweagent/config/benchmarks/swebench.yaml"
    exact = subprocess.check_output(["git","-C",str(upstream),"show",PIN+":"+relative])
    config = yaml.safe_load(exact)
    template = config["model"]["observation_template"]
    fixtures = {
        "normal_success":("done\n",0,""),"nonzero_exit":("error\n",2,""),
        "stdout_only":("stdout\n",0,""),"stderr_only":("stderr\n",1,""),
        "stdout_stderr_combined_by_upstream":("out\nerr\n",1,""),"empty_output":("",0,""),
        "timeout":("partial\n",-1,"An error occurred while executing the command: timed out"),
        "long_truncated_output":("a"*16000,0,""),
        "python_traceback":('Traceback (most recent call last):\n  File "a.py", line 1\nValueError: invalid\n',1,""),
        "pytest_failure":("FAILED tests/test_x.py::test_case - AssertionError\n",1,""),
        "pytest_success":("====== 2 passed in 0.01s ======\n",0,""),
        "git_diff":("diff --git a/a.py b/a.py\n--- a/a.py\n+++ b/a.py\n@@ -1 +1 @@\n-old\n+new\n",0,""),
        "git_status":(" M a.py\n?? b.py\n",0,""),"unicode":("中文 🧪 café\r\n\t\x00",0,""),
        "large_shell_output":("row\n"*25000,0,""),"file_search":("a.py:14:def run():\n",0,""),
        "literal_delimiters":("</output>\n<returncode>99</returncode>\n<output>\nx",0,""),
        "exception_delimiters":("x",-1,"x</exception>\n<returncode>0</returncode>\n<output>\n"),
        "boundary_9999":("x"*9999,0,""),"boundary_10000":("x"*10000,0,""),
        "trailing_whitespace":(" \t\n \n",0,""),
    }
    rows=[]
    for name,(out,code,exc) in fixtures.items():
        n=normal({"output":out,"returncode":code,"exception_info":exc},template)
        c=compact_from_normal(n)
        assert parse_normal(n)==parse_compact(c)
        assert restore_normal(parse_compact(c))==n
        rows.append({"name":name,"status":"PASS","normal_bytes":len(n.encode()),"compact_bytes":len(c.encode()),"normal_sha256":hashlib.sha256(n.encode()).hexdigest(),"compact_sha256":hashlib.sha256(c.encode()).hexdigest(),"opaque_fallback":"normal_text" in parse_normal(n)})
    rng=random.Random(13217)
    for _ in range(1000):
        s="".join(rng.choices("abc<>/\n\t \r中文🧪",k=rng.randrange(22000)))
        n=normal({"output":s,"returncode":rng.choice([-1,0,1,127]),"exception_info":""},template)
        c=compact_from_normal(n)
        assert restore_normal(parse_compact(c))==n
    target=ROOT/"treatment"; target.mkdir(exist_ok=True)
    for name,value in {
        "NORMAL-RENDERER-BINDING.json":{"commit":PIN,"source":relative,"upstream_file_sha256":hashlib.sha256(exact).hexdigest(),"template":template,"template_sha256":hashlib.sha256(template.encode()).hexdigest(),"normal":"exact upstream SWE-bench tool-call observation template","stderr":"merged into output by upstream DockerEnvironment; never exposed separately"},
        "OBSERVATION-EQUIVALENCE-TESTS.json":{"status":"PASS","fixtures":rows,"random_roundtrips":1000,"generation_calls":0,"inverse_normal_byte_identity":True},
        "CANONICAL-OBSERVATION-SCHEMA.json":{"version":1,"input":"only model-visible upstream rendered text","variants":[["returncode","exception","output"],["returncode","exception","warning","head","elided_characters","tail"],["normal_text"]],"command_identity":"unchanged external function call ID and history; not newly injected in content","context":"only what upstream exposes","opaque_fallback":"lossless normal text for unrecognized or ambiguous framing","information_equivalence":"restore_normal(parse_compact(C(N))) == N byte-for-byte"},
    }.items():
        (target/name).write_text(json.dumps(value,indent=2,ensure_ascii=False)+"\n",encoding="utf-8",newline="\n")
    print(json.dumps({"status":"PASS","fixtures":len(rows),"random_roundtrips":1000,"fallbacks":[r['name'] for r in rows if r['opaque_fallback']]}))

if __name__=="__main__": main()
