"""Create and count the H3 binding for the registered tool_service interface.

Reads public interface/language sources only. No provider or task input.
"""
import argparse
import hashlib
import json
from pathlib import Path

from tool_service import schemas

ROOT = Path(__file__).resolve().parents[1]
COMMON = '''You are a coding agent. Complete the public maintenance request using the supplied tools. The whole project is readable and searchable. Changes are limited to the task's core component; the common guard checks the write scope during preparation and publication. No writable-path or declaration list is supplied.
除非任务要求，不要改变现有导出函数的名称与签名。
All arms use the same compact ALVA syntax and language reference, reproduced below from studies/syntax-01/GRAMMAR.md. Project-relative source paths refer to the baseline. Exploration reads the baseline, not an unpublished candidate.
Call revision({}) to obtain the current view_id. Each prepare_change forms one complete atomic candidate from that view and runs the common check, build, tests and scope guard. Publish only a passing prepared proposal with publish_change({proposal_id}); a successful publication ends the slot. finish({}) stops without publication. Report the outcome accurately.
Replies are plain text, at most 12000 UTF-8 bytes each. A code header can contain a result handle and next byte offset. continue_result({handle, offset}) reads the next outer UTF-8 byte page. Byte offsets are not line numbers. Use only documented continuation positions. check({}) and test({}) inspect the current Native draft through the common pipeline.
Language reference:
'''
TEXT = '''list_files({}) lists public project paths. read({path,start,count}) reads exact source lines; start is one-based and count is 1 through 120. search({pattern}) searches all public sources with a bounded regular expression. prepare_change({view_id,replacements:[{path,old,new}]}) submits exact replacements together: each nonempty old text must match exactly once at that step. All replacements are evaluated as one candidate.'''
EXTRA = '''definition({symbol}) returns compiler-indexed definition locations for a qualified symbol. references({symbol,kind}) returns locations for a qualified function or type; kind is function or type. outline({module}) returns declaration locations without bodies.'''
NATIVE = '''read_target({function}) reads a fully qualified function. read_type({name}) reads a fully qualified type. search_functions({query,impact?,offset?}) searches public function declarations and referenced identifiers; impact=function or impact=type requests callers or type users for a qualified query. An omitted offset starts at zero. Returned native search continuation offsets are distinct from outer UTF-8 byte page offsets; finish the current outer result before advancing the native offset. Search matches AIR identifiers and text values; it does not promise arbitrary source-substring matching across syntax nodes.
prepare_change({view_id,edits:[{kind,target,source}]}) submits an atomic declaration batch. kind is body, function, type, add_function, add_type, delete_function, delete_type, exports, or module. Function/type targets are fully qualified module.entity names; exports/module targets are module names. source is compact ALVA syntax: a body, complete declaration, export declaration, or complete module respectively. Deletions use an empty source. Tool schemas supply the exact argument structure.'''


def digest(data, tokenizer):
    return {"sha256": hashlib.sha256(data).hexdigest(), "bytes": len(data),
            "tokens": len(tokenizer.encode(data.decode(), add_special_tokens=False).ids)}


def build(tokenizer_path, output):
    from tokenizers import Tokenizer
    tok = Tokenizer.from_file(str(tokenizer_path))
    output.mkdir(parents=True, exist_ok=False)
    language = (ROOT.parent / "syntax-01/GRAMMAR.md").read_bytes().replace(b"\r\n", b"\n")
    common = COMMON.encode() + language
    (output / "common.txt").write_bytes(common)
    arms = {}
    for arm, description in {"T0": TEXT, "T1": TEXT + "\n" + EXTRA, "N": NATIVE}.items():
        arm_bytes = (description + "\n").encode()
        system = common + b"\n" + arm_bytes
        schema = json.dumps(schemas(arm), ensure_ascii=False, separators=(",", ":")).encode()
        (output / (arm + ".txt")).write_bytes(arm_bytes)
        (output / (arm + "-system.txt")).write_bytes(system)
        (output / (arm + "-schema.json")).write_bytes(schema)
        arms[arm] = {"system": digest(system, tok), "schema": digest(schema, tok),
                     "binding_sha256": hashlib.sha256(system + b"\0" + schema).hexdigest(),
                     "system_parts": ["common.txt", arm + ".txt"], "join": "one LF, no trimming"}
        arms[arm]["total_tokens"] = arms[arm]["system"]["tokens"] + arms[arm]["schema"]["tokens"]
    result = {"study": "SCALE-01", "stage": "H3", "date": "2026-11-29",
              "interface": "runner/tool_service.py:schemas", "arms": arms,
              "tokenizer_sha256": hashlib.sha256(tokenizer_path.read_bytes()).hexdigest(),
              "language": digest(language, tok), "common": digest(common, tok),
              "tokenizer_add_special_tokens": False,
              "model_api_calls": 0,
              "author_declaration": "This independent H3/H5 session has not read sealed task content, task cards, reference solutions, hidden checks, private receipts, or prior experimental tasks/trajectories. Only specified planning inputs, public runner/dependency code and public corpus source were used.",
              "controlled_180_cell_binding": "PENDING_EXTERNAL_CONTROLLED_EXECUTOR",
              "binding_formula": "SHA256(exact system UTF-8 bytes || NUL || compact schema UTF-8 bytes)"}
    (ROOT / "H3-PROMPTS.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--tokenizer", type=Path, required=True)
    p.add_argument("--output", type=Path, required=True)
    a = p.parse_args()
    print(json.dumps(build(a.tokenizer, a.output), ensure_ascii=False, indent=2))
