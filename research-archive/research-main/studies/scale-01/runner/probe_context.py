"""Exercise actual public-corpus tool reads; no sealed tasks or model requests."""
import argparse
import hashlib
import json
import re
from pathlib import Path
import tempfile
import tomllib

from integrations.codex.maintenance_host import AgentProcess, project_source_loader
from replay_s1 import project_files
from shared_pipeline import CompilerDrafts, SharedHost
from local_tool_service import ToolService


def run(args):
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(args.tokenizer))
    tokenize = lambda text: tokenizer.encode(text, add_special_tokens=False).ids
    compiler = CompilerDrafts(args.alva)
    baseline = project_files(args.project)
    _, declarations = compiler.describe(baseline)
    manifest = tomllib.loads(baseline["alva.toml"].decode())
    path = manifest["modules"]["build.model"]
    text = baseline[path].decode()
    start = text.index("fn state_label(")
    following = re.search(r"(?m)^fn ", text[start + 1:])
    end = start + 1 + following.start() if following else len(text)
    expected = text[start:end].strip()
    line = text[:start].count("\n") + 1
    count = len(expected.splitlines())
    rows, language = [], []
    with tempfile.TemporaryDirectory(prefix="scale01-context-") as temporary:
        for arm in ("T0", "T1", "N"):
            project = Path(temporary) / arm
            for name, data in baseline.items():
                target = project / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            host = SharedHost(lambda: AgentProcess(args.alva), project / "alva.toml",
                              {"component_modules": [m for m in manifest["modules"] if m != "scale.entry"]},
                              project_source_loader(project / "alva.toml"), None, projection="compact_multiline")
            service = ToolService(arm, host, compiler, tokenize)
            try:
                assert service.call("open_project", {})["status"] == "READY"
                lang = service.call("read_language", {})["content"].split("\n", 1)[1]
                language.append(lang)
                if arm == "N":
                    result = service.call("read_target", {"function": "build.model.state_label"})
                    for mode, query in (("name", "state_label"), ("text", "state_label"),
                                        ("callers", "build.model.state_label"), ("type_users", "build.model.BuildState")):
                        service.call("search_functions", {"mode": mode, "query": query})
                    service.call("read_type", {"name": "build.model.BuildState"})
                else:
                    result = service.call("read_lines", {"path": path, "start": line, "count": count})
                    service.call("search_text", {"pattern": "state_label"})
                    if arm == "T1":
                        service.call("definitions", {"symbol": "build.model.state_label"})
                        service.call("references", {"symbol": "build.model.state_label", "kind": "function"})
                        service.call("outline", {"module": "build.model"})
                code = result["content"].split("\n", 1)[1]
                records = service.receipt()["tools"]
                assert all(r.get("status") not in ("REJECTED", "UNKNOWN", "TIMEOUT") for r in records)
                assert code == expected + "\n"
                rows.append({"arm": arm, "reply_tokens": len(tokenize(result["content"])),
                             "code_tokens": len(tokenize(code)), "normalized_code_sha256": hashlib.sha256(code.strip().encode()).hexdigest(),
                             "tools": records, "passed": True})
            finally:
                service.close()
    assert len(set(language)) == 1
    return {"zero_model_calls": True, "private_tasks_read": False,
            "compiler_sha256": hashlib.sha256(args.alva.read_bytes()).hexdigest(),
            "same_language_bytes": True, "same_code_after_boundary_whitespace": True,
            "source_byte_identity_claimed": True, "cases": rows}


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("project", "alva", "tokenizer", "output"):
        p.add_argument("--" + name, type=lambda s: Path(s).resolve(), required=True)
    args = p.parse_args()
    with args.output.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(run(args), stream, indent=2)
        stream.write("\n")
