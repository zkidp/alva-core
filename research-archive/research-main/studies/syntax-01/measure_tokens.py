"""Count projected text through the real AEP and Host interfaces, without model calls."""
import argparse
import hashlib
import subprocess
import json
from pathlib import Path
import statistics
import sys
import tempfile

import tiktoken


def quantile(values, q):
    values = sorted(values)
    index = (len(values) - 1) * q
    lo = int(index)
    hi = min(lo + 1, len(values) - 1)
    return values[lo] + (values[hi] - values[lo]) * (index - lo)


def summary(rows, key):
    entries = [(row["function"], row["formats"]["sexpr"][key], row["formats"]["new"][key])
               for row in rows if row["formats"]["sexpr"][key]]
    change = [(name, 100 * (old - new) / old, old, new) for name, old, new in entries]
    return {
        "totals": {mode: sum(row["formats"][mode][key] for row in rows)
                   for mode in ("sexpr", "old", "new")},
        "new_reduction_percent": {
            "median": statistics.median(v[1] for v in change) if change else None,
            "p10": quantile([v[1] for v in change], .1) if change else None,
            "p90": quantile([v[1] for v in change], .9) if change else None,
            "longer": sum(v[1] < 0 for v in change),
            "worst": sorted(change, key=lambda v: (v[1], v[0]))[:5],
        },
    }


class CountNative:
    def __init__(self, binary, project, projection, host_module):
        self.host_module = host_module
        self.native = host_module.AgentProcess(binary)
        self.path = project
        self.projection = projection
        self.tx = self.read("begin_transaction", project=project)["transaction_id"]

    def read(self, tool, **args):
        answer = self.native.request("tools/call", {"name": tool, "arguments": args})
        if answer["isError"]:
            raise RuntimeError((tool, args, answer["structuredContent"]))
        return answer["structuredContent"]

    def collect(self, name, *, legacy_context):
        options = {"projection": "compact"} if self.projection == "compact" else {}
        info = self.read("read_function", transaction_id=self.tx, function=name, **options)
        if legacy_context:
            options = {}
        context = self.read("read_function_context", transaction_id=self.tx, function=name, **options)

        class ReadOnlyHost(self.host_module.MaintenanceHost):
            def _call(host, operation, **kwargs):
                return info if operation == "read_function" else context

        # Reuse the actual Host formatting and response serialization, with a
        # constant view id. A session is shared per format for efficient reads.
        host = ReadOnlyHost(lambda: None, self.path, {"authorized_functions": [name]},
                            None, None, projection=self.projection, clock=lambda: 0)
        host.view = {"id": "view_" + "0" * 24, "function": name, "expires": 1}
        value = host.invoke("read_target", {"function": name})
        assert value["status"] == "READY", value
        response = self.host_module.tool_result(value)
        return {
            "body": info["body"], "signature": info["declaration"],
            "context_types": context["types"],
            "read_target": json.dumps(response["structuredContent"], ensure_ascii=True),
            "read_target_mcp": json.dumps(response, ensure_ascii=True),
            "hash": info["body_revision"],
        }

    def close(self):
        try:
            self.read("abort_transaction", transaction_id=self.tx)
        finally:
            self.native.close()


def function_names(binary, path, host_module):
    native = host_module.AgentProcess(binary)
    def call(name, **arguments):
        answer = native.request("tools/call", {"name": name, "arguments": arguments})
        if answer["isError"]:
            raise RuntimeError((name, answer["structuredContent"]))
        return answer["structuredContent"]
    try:
        tx = call("begin_transaction", project=path)["transaction_id"]
        snapshot = call("inspect_scope_heads", transaction_id=tx)
        ns = snapshot["nodes"]
        names = []
        for entity in snapshot["module_order"]:
            module = ns[snapshot["project"]["modules"][entity]]
            names.extend(module["fields"]["name"] + "." + ns[rev]["fields"]["name"]
                         for rev in module["slots"]["functions"])
        call("abort_transaction", transaction_id=tx)
        return names
    finally:
        native.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--core", type=Path, required=True)
    parser.add_argument("--old", type=Path, required=True)
    parser.add_argument("--new", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.core = args.core.resolve()
    args.old = args.old.resolve()
    args.new = args.new.resolve()
    sys.path.insert(0, str(args.core.resolve()))
    from integrations.codex import maintenance_host

    generator_path = Path(__file__).resolve().parents[1] / "scale-01" / "g0" / "gen_corpus.py"
    encoding_names = ["o200k_base", "cl100k_base"]
    encodings = {name: tiktoken.get_encoding(name) for name in encoding_names}
    result = {
        "tokenizer_version": tiktoken.__version__,
        "binaries_sha256": {name: hashlib.sha256(path.read_bytes()).hexdigest()
                            for name, path in (("old", args.old), ("new", args.new))},
        "corpora": {},
    }
    with tempfile.TemporaryDirectory(prefix="alva-syntax-") as tmp:
        synthetic = Path(tmp) / "synthetic"
        subprocess.run([sys.executable, str(generator_path), str(args.core / "examples/build_system"),
                        str(synthetic), "76000"], check=True)
        datasets = [
            ("real", args.core / "examples/build_system/alva.toml"),
            ("real", args.core / "examples/store_split/alva.toml"),
            ("synthetic_g0_s1", synthetic / "alva.toml"),
        ]
        for group, path in datasets:
            functions = function_names(args.new, str(path), maintenance_host)
            clients = {
                "sexpr": CountNative(args.new, str(path), "sexpr", maintenance_host),
                "old": CountNative(args.old, str(path), "compact", maintenance_host),
                "new": CountNative(args.new, str(path), "compact", maintenance_host),
            }
            corpus = result["corpora"].setdefault(group, {"rows": []})
            try:
                for name in functions:
                    samples = {mode: client.collect(name, legacy_context=mode == "old")
                               for mode, client in clients.items()}
                    assert len({s["hash"] for s in samples.values()}) == 1, name
                    row = {"function": name, "tokens": {}}
                    for encoding, tokenizer in encodings.items():
                        count = lambda text: len(tokenizer.encode_ordinary(text))
                        row["tokens"][encoding] = {"formats": {
                            mode: {k: (sum(count(t) for t in v) if isinstance(v, list) else count(v))
                                   for k, v in sample.items() if k != "hash"}
                            for mode, sample in samples.items()}}
                    corpus["rows"].append(row)
            finally:
                for client in clients.values():
                    client.close()
        for corpus in result["corpora"].values():
            corpus["functions"] = len(corpus["rows"])
            corpus["summary"] = {
                encoding: {key: summary([dict(row["tokens"][encoding], function=row["function"]) for row in corpus["rows"]], key)
                           for key in ("body", "signature", "context_types", "read_target", "read_target_mcp")}
                for encoding in encoding_names}
    args.out.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    for name, corpus in result["corpora"].items():
        for encoding, data in corpus["summary"].items():
            print(name, corpus["functions"], encoding, data["body"])


if __name__ == "__main__":
    main()
