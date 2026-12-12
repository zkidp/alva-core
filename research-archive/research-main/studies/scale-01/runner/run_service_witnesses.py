"""Zero-model sealed witnesses through the public dispatcher, not direct Host calls."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import tomllib
import zipfile

from integrations.benchmark_runtime_v2.sandbox import SDK
from integrations.codex.maintenance_host import AgentProcess, project_source_loader
from qualify_linux import SEAL
from qualify_scales import project_reference
from replay_s1 import RecordedEvaluator, project_files
from shared_pipeline import CompilerDrafts, SharedHost, source_edits
from tool_service import ToolService, schemas


def checked_prompt_bindings(manifest_path, tokenizer_path, tokenize):
    """Verify every byte of the H3 input before reading the sealed archive."""
    manifest = json.loads(manifest_path.read_bytes())
    if manifest["interface"] != "runner/tool_service.py:schemas":
        raise ValueError("Unexpected H3 interface")
    if manifest["tokenizer_sha256"] != hashlib.sha256(tokenizer_path.read_bytes()).hexdigest():
        raise ValueError("Unexpected H3 tokenizer")
    folder = manifest_path.parent / "runner" / "h3-prompts"
    result = {}
    for arm in ("T0", "T1", "N"):
        pin = manifest["arms"][arm]
        system = (folder / f"{arm}-system.txt").read_bytes()
        schema = (folder / f"{arm}-schema.json").read_bytes()
        if system != b"\n".join((folder / name).read_bytes() for name in pin["system_parts"]):
            raise ValueError("H3 system assembly mismatch")
        live_schema = json.dumps(schemas(arm), ensure_ascii=False, separators=(",", ":")).encode()
        if schema != live_schema:
            raise ValueError("H3 live schema mismatch")
        for label, data in (("system", system), ("schema", schema)):
            observed = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest(),
                        "tokens": len(tokenize(data.decode()))}
            if observed != pin[label]:
                raise ValueError(f"H3 {label} pin mismatch")
        binding = hashlib.sha256(system + b"\0" + schema).hexdigest()
        if binding != pin["binding_sha256"]:
            raise ValueError("H3 combined binding mismatch")
        result[arm] = (binding, schema)
    return result


def run(args):
    from tokenizers import Tokenizer
    tokenizer = Tokenizer.from_file(str(args.tokenizer))
    tokenize = lambda text: tokenizer.encode(text, add_special_tokens=False).ids
    bindings = (checked_prompt_bindings(args.h3_prompts, args.tokenizer, tokenize)
                if args.h3_prompts is not None else None)
    binary_sha = hashlib.sha256(args.alva.read_bytes()).hexdigest()
    compiler = CompilerDrafts(args.alva)
    sdk = SDK(args.alva, args.toolchain, args.registry)
    if hashlib.sha256(args.archive.read_bytes()).hexdigest() != SEAL:
        raise ValueError("Unexpected sealed archive digest")
    with zipfile.ZipFile(args.archive) as archive, tempfile.TemporaryDirectory(prefix="scale01-service-") as tmp:
        root = Path(tmp)
        tasks = sorted(name for name in archive.namelist() if name.endswith("/reference.patch"))
        if len(tasks) != 18:
            raise ValueError("Expected 18 sealed references")
        if args.tasks:
            tasks = [name for name in tasks if Path(name).parent.name in args.tasks]
            if len(tasks) != len(set(args.tasks)):
                raise ValueError("Unknown or duplicate task selection")
        references = {}
        for patch in tasks:
            task = Path(patch).parent.name
            folder = root / task
            folder.mkdir()
            references[task] = project_reference(archive, patch, args.original_s1, compiler, folder / "reference")
        with args.receipts.open("x", encoding="utf-8") as receipts:
            for size in args.sizes:
                baseline = project_files(args.corpus / size)
                _, before = compiler.describe(baseline)
                modules = tomllib.loads((args.original_s1 / "alva.toml").read_text(encoding="utf-8"))["modules"]
                policy = {"component_modules": [module for module in modules if module != "scale.entry"],
                          "allow_component_externs": True}
                for patch in tasks:
                    task = Path(patch).parent
                    candidate = dict(baseline, **references[task.name])
                    expected, after = compiler.describe(candidate)
                    edits = source_edits(before, after, candidate)
                    replacements = [{"path": name, "old": data.decode(), "new": candidate[name].decode()}
                                    for name, data in baseline.items() if data != candidate[name]]
                    assertions = "\n#[cfg(test)]\nmod wp2 {\n" + archive.read((task / "verifier/behavior.rs").as_posix()).decode() + "\n}\n"
                    for arm in ("T0", "T1", "N"):
                        with tempfile.TemporaryDirectory(dir=root, prefix="slot-") as slot:
                            project = Path(slot)
                            for name, data in baseline.items():
                                path = project / name
                                path.parent.mkdir(parents=True, exist_ok=True)
                                path.write_bytes(data)
                            evaluator = RecordedEvaluator(sdk, "scale01", assertions=assertions)
                            host = SharedHost(lambda: AgentProcess(args.alva), project / "alva.toml", policy,
                                              project_source_loader(project / "alva.toml"), evaluator, projection="compact_multiline")
                            service = ToolService(arm, host, compiler, baseline)
                            row = {"size": size, "task": task.name, "arm": arm, "passed": False}
                            observed = []
                            def call(name, arguments):
                                content = service.call(name, arguments)
                                reply = json.loads(content)
                                observed.append({"name": name, "status": reply.get("status"),
                                                 "reply_bytes": len(content.encode()),
                                                 "reply_tokens": len(tokenize(content))})
                                return reply
                            try:
                                if bindings is not None:
                                    binding, schema = bindings[arm]
                                    if json.dumps(service.tools, ensure_ascii=False, separators=(",", ":")).encode() != schema:
                                        raise ValueError("Slot advertised a different schema")
                                    row["h3_binding_sha256"] = binding
                                view = call("revision", {})
                                prepared = call("prepare_change", {"view_id": view["view_id"],
                                    **({"edits": edits} if arm == "N" else {"replacements": replacements})})
                                row["prepared"] = prepared
                                if prepared["status"] == "PREPARED":
                                    published = call("publish_change", {"proposal_id": prepared["proposal_id"]})
                                    row["published"] = published
                                    row["passed"] = (published["status"] == "PUBLISHED"
                                                     and published["fresh_authority_matches"] is True
                                                     and published["commit"]["revision"] == expected)
                                row["evaluation"] = getattr(evaluator, "last_receipt", None)
                            finally:
                                row["service"] = {"tools": observed, "binary_sha256": binary_sha}
                                receipts.write(json.dumps(row) + "\n")
                                receipts.flush()
                                service.close()
                            print(json.dumps({key: row[key] for key in ("size", "task", "arm", "passed")}), flush=True)
                            if not row["passed"]:
                                raise RuntimeError("Witness failure: stop and inspect private receipt")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("archive", "original-s1", "corpus", "alva", "toolchain", "registry", "receipts", "tokenizer"):
        parser.add_argument("--" + name, type=lambda value: Path(value).resolve(), required=True)
    parser.add_argument("--sizes", nargs="+", choices=("S1", "S2", "S3", "S4"), default=["S1", "S2", "S3", "S4"])
    parser.add_argument("--tasks", nargs="+")
    parser.add_argument("--h3-prompts", type=Path, help="H3-PROMPTS.json for bound replay")
    run(parser.parse_args())
