"""Explicitly gated registered-run assembly. No request occurs during validation."""
import argparse
import hashlib
import itertools
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import tempfile
import zipfile

from study_ledger import CAP, FLASH_INPUT_BOUND, StudyLedger, LedgerHold
from tool_service import schemas
from local_scheduler import make_schedule
from wp6_o3 import O3_SHA256, evaluate_files


HERE = Path(__file__).resolve().parent
CURRENT_GATE = HERE.parent / "MODEL-GATE.json"
O2_PATH = HERE.parent / "O2-DECISIONS.json"
O2_SHA256 = "47289558dc51683eb36e4be5e4d2e04cbfb5bcf2921aaababbc4ab6ebc929772"
H3_PATH = HERE.parent / "H3-PROMPTS.json"
H3_SHA256 = "0e21bcc9d30eb0e51f4761713694b884822c505f51a2d29b26c072c98a7085e8"
O3_PATH = HERE.parent / "O3-PRE-PILOT-DECISION.md"
H3_COMPILER_SHA256 = "c0af9057233c76adfbe5eafd54aae78c6478f6af4486ae68ea6598c642e38915"
H3_REPLAY_RECEIPTS_SHA256 = "c01649f51c7b97984eb4abd74a01dea10c06541dd32c10cc4733e49e5155cc2c"
H3_RUNNER_COMMIT = "b1bacec1e7b0f1830ad7ab94ee737f1b37727800"
H3_CORE_COMMIT = "d975eb9fa194031cdfa147876517f84d81c4d47c"
WP2_SEAL_SHA256 = "cd1eaabcb53e429fbfd61ef3bcd7e046c7336bc7c3e9d464708629e7f5c87641"
WP6_LIMITS = {"observations": 150, "reported_tokens": 2_000_000, "active_seconds": 900}
WP6_PILOTS = {"L01", "X02", "D05"}
WP6_SEED = "SCALE-01-WP6|" + WP2_SEAL_SHA256


class GateRejected(ValueError):
    pass


def sha(data):
    return hashlib.sha256(data).hexdigest()


def credential_from_env(name):
    return os.environ.pop(name, None)


def read_gates(path):
    if Path(path).resolve() != CURRENT_GATE.resolve():
        raise GateRejected("CURRENT_STUDY_GATE_REQUIRED")
    gates = json.loads(Path(path).read_bytes())
    if gates.get("study") != "SCALE-01":
        raise GateRejected("GATE_STUDY_MISMATCH")
    if gates.get("WP4", {}).get("status") != "PASS":
        raise GateRejected("WP4_NOT_PASS")
    review = gates["WP4"]
    if (review.get("reviewed_runner") != H3_RUNNER_COMMIT or
            review.get("report") != "H4-INDEPENDENT-REVIEW.md" or
            sha(CURRENT_GATE.with_name(review["report"]).read_bytes()) != review.get("report_sha256")):
        raise GateRejected("WP4_SIGNED_REVIEW_NOT_BOUND")
    if (gates.get("WP5") != {"status": "TERMINATED_INSTRUMENT_UNUSABLE", "decision": O2_PATH.name}
            or sha(O2_PATH.read_bytes()) != O2_SHA256):
        raise GateRejected("WP5_O2_TERMINATION_NOT_BOUND")
    h7 = gates.get("H7", {})
    spent = h7.get("reported_total_tokens_spent")
    if (h7.get("status") != "PASS" or not isinstance(h7.get("ledger_id"), str) or not h7["ledger_id"]
            or type(spent) is not int or not 0 <= spent < CAP or h7.get("remaining_tokens") != CAP - spent
            or h7.get("o2_sha256") != O2_SHA256
            or not re.fullmatch(r"[0-9a-f]{64}", h7.get("ledger_path_sha256") or "")):
        raise GateRejected("H7_NOT_CONFIRMED")
    return gates


def tree_hash(path):
    rows = {}
    for item in sorted(path.rglob("*")):
        if item.is_symlink():
            raise GateRejected("SYMLINK_IN_FROZEN_TREE")
        if item.is_file():
            rows[item.relative_to(path).as_posix()] = sha(item.read_bytes())
    return sha(json.dumps(rows, sort_keys=True, separators=(",", ":")).encode())


def validate_o3_and_replay(frozen, paths):
    o3 = paths[frozen["o3"]]
    if o3.read_bytes() != O3_PATH.read_bytes() or sha(o3.read_bytes()) != O3_SHA256:
        raise GateRejected("O3_GIT_BLOB_NOT_BOUND")
    replay = json.loads(paths[frozen["h3_replay"]].read_bytes())
    if (sha(paths[frozen["binary"]].read_bytes()) != H3_COMPILER_SHA256 or
            frozen.get("core_commit") != H3_CORE_COMMIT or
            replay.get("compiler_sha256") != H3_COMPILER_SHA256 or
            replay.get("runner_commit") != H3_RUNNER_COMMIT or replay.get("binding_sha256") != H3_SHA256 or
            replay.get("repaired_h3_receipt_sha256") != H3_REPLAY_RECEIPTS_SHA256 or
            replay.get("published_revision_matches_h1") != 180 or
            replay.get("published_revision_matches_original_h3") != 180 or replay.get("generation_calls") != 0):
        raise GateRejected("H3_OFFICIAL_REPLAY_NOT_BOUND")


def validate_run(freeze_path, expected_freeze_sha256, gates_path):
    # Check the live stop decision before touching any sealed task, credential,
    # compiler, model transport or potentially expensive dependency tree.
    gates = read_gates(gates_path)
    freeze_path = Path(freeze_path).resolve()
    raw = freeze_path.read_bytes()
    if sha(raw) != expected_freeze_sha256:
        raise GateRejected("FREEZE_MANIFEST_HASH_MISMATCH")
    frozen = json.loads(raw)
    if frozen.get("study") != "SCALE-01" or frozen.get("status") != "FROZEN" or frozen.get("stage") not in ("WP6", "WP7"):
        raise GateRejected("REGISTERED_FROZEN_WP6_OR_WP7_REQUIRED")
    if frozen["stage"] == "WP7" and gates.get("WP6", {}).get("status") != "PASS":
        raise GateRejected("WP6_NOT_PASS")
    if frozen.get("ledger_id") != gates["H7"]["ledger_id"]:
        raise GateRejected("STUDY_LEDGER_H7_MISMATCH")
    paths = {}
    for label, descriptor in frozen["files"].items():
        source = freeze_path.parent / descriptor["path"]
        path = source.resolve()
        if source.is_symlink() or not path.is_file() or sha(path.read_bytes()) != descriptor["sha256"]:
            raise GateRejected("FROZEN_FILE_HASH_MISMATCH:" + label)
        paths[label] = path
    for label, descriptor in frozen["trees"].items():
        path = (freeze_path.parent / descriptor["path"]).resolve()
        if not path.is_dir() or tree_hash(path) != descriptor["sha256"]:
            raise GateRejected("FROZEN_TREE_HASH_MISMATCH:" + label)
        paths[label] = path
    for reference in ("gates", "schedule", "draw", "archive", "schemas", "h3_prompts", "policy", "language",
                      "binary", "tokenizer", "toolchain", "registry", "python_dependencies", "o3", "h3_replay"):
        if frozen.get(reference) not in paths:
            raise GateRejected("REQUIRED_FROZEN_INPUT_MISSING:" + reference)
    if paths[frozen["gates"]] != Path(gates_path).resolve():
        raise GateRejected("GATE_PATH_NOT_FROZEN")
    if frozen["stage"] == "WP7":
        o3_result = evaluate_files(*(paths[frozen[key]] for key in ("wp6_freeze", "wp6_schedule", "wp6_receipts")))
        wp6 = gates["WP6"]
        if (o3_result["status"] != "PASS" or
                any(wp6.get(key) != o3_result[key] for key in
                    ("wp6_freeze_sha256", "wp6_receipts_sha256", "o3_sha256"))):
            raise GateRejected("WP6_MACHINE_O3_NOT_PASS")
    # Pin every Python file actually shipped in this runner, including this CLI.
    pinned_code = {paths[label] for label in frozen["code_files"]}
    if not set(HERE.glob("*.py")) <= pinned_code:
        raise GateRejected("RUNNER_CODE_NOT_FULLY_PINNED")
    if frozen["python_version"] != sys.version:
        raise GateRejected("PYTHON_VERSION_MISMATCH")
    if not isinstance(frozen.get("api_parameters"), dict):
        raise GateRejected("EXPLICIT_VENDOR_PARAMETERS_OBJECT_REQUIRED")
    if any(key in frozen["api_parameters"] for key in ("messages", "tools", "api_key", "authorization")):
        raise GateRejected("INVALID_FROZEN_API_PARAMETERS")
    parameters = frozen["api_parameters"]
    if (set(parameters) != {"model", "thinking", "reasoning_effort", "stream", "max_tokens"}
            or parameters.get("model") != "deepseek-flash" or parameters.get("thinking") != {"type": "enabled"}
            or parameters.get("reasoning_effort") != "low" or parameters.get("stream") is not False
            or frozen.get("endpoint") != "https://api.deepseek.com/chat/completions"):
        raise GateRejected("REGISTERED_FLASH_CHAT_CONTRACT_REQUIRED")
    max_tokens = parameters.get("max_tokens")
    if type(max_tokens) is not int or not 1 <= max_tokens <= 393216:
        raise GateRejected("FROZEN_OUTPUT_BOUND_REQUIRED")
    if frozen.get("reservation_input_tokens") != FLASH_INPUT_BOUND:
        raise GateRejected("CONSERVATIVE_INPUT_BOUND_NOT_BOUND")
    if not re.fullmatch(r"[A-Za-z_][A-Za-z0-9_]*", frozen["credential_env"]):
        raise GateRejected("CREDENTIAL_ENV_NAME_REQUIRED")
    if set(frozen["limits"]) != {"observations", "reported_tokens", "active_seconds"} or any(
            type(value) not in (int, float) or value <= 0 for value in frozen["limits"].values()):
        raise GateRejected("EXPLICIT_POSITIVE_LIMITS_REQUIRED")
    if any(type(frozen["limits"][key]) is not int for key in ("observations", "reported_tokens")):
        raise GateRejected("INTEGER_OBSERVATION_AND_TOKEN_LIMITS_REQUIRED")
    schedule = json.loads(paths[frozen["schedule"]].read_bytes())
    draw = json.loads(paths[frozen["draw"]].read_bytes())
    selected = set()
    for category in draw["draw"].values():
        selected.update([category["pilot"]] if frozen["stage"] == "WP6" else category["formal"])
    if frozen["stage"] == "WP6" and (selected != WP6_PILOTS or frozen["sizes"] != ["S1", "S4"] or
                                     frozen["repetitions"] != 2 or frozen["limits"] != WP6_LIMITS):
        raise GateRejected("WP6_H0_DESIGN_MISMATCH")
    if type(frozen["repetitions"]) is not int or frozen["repetitions"] < 1:
        raise GateRejected("EXPLICIT_REPETITIONS_REQUIRED")
    expected = set(itertools.product(selected, frozen["sizes"], ("T0", "T1", "N"), range(1, frozen["repetitions"] + 1)))
    try:
        actual = [(entry["task"], entry["size"], entry["arm"], entry["repeat"]) for entry in schedule]
    except (KeyError, TypeError):
        raise GateRejected("INVALID_FROZEN_SCHEDULE") from None
    if len(actual) != len(set(actual)) or set(actual) != expected:
        raise GateRejected("SCHEDULE_NOT_REGISTERED_CARTESIAN_SET")
    if frozen["stage"] == "WP6" and (frozen.get("schedule_seed") != WP6_SEED or
                                    schedule != make_schedule(selected, ["S1", "S4"], 2, WP6_SEED)):
        raise GateRejected("WP6_FROZEN_ORDER_MISMATCH")
    prompts = {}
    h3 = paths[frozen["h3_prompts"]].read_bytes()
    if h3 != H3_PATH.read_bytes() or sha(h3) != H3_SHA256:
        raise GateRejected("H3_MANIFEST_NOT_BOUND")
    h3 = json.loads(h3)
    if (h3.get("interface") != "runner/tool_service.py:schemas"
            or h3.get("tokenizer_sha256") != sha(paths[frozen["tokenizer"]].read_bytes())):
        raise GateRejected("H3_INTERFACE_OR_TOKENIZER_MISMATCH")
    for arm in ("T0", "T1", "N"):
        parts = frozen["prompts"][arm]
        prompts[arm] = b"\n".join(paths[label].read_bytes() for label in parts).decode("utf-8")
        frozen_schema = json.loads(paths[frozen["schemas"]].read_bytes())[arm]
        if frozen_schema != schemas(arm):
            raise GateRejected("RUNTIME_SCHEMA_FREEZE_MISMATCH")
        schema_bytes = json.dumps(schemas(arm), ensure_ascii=False, separators=(",", ":")).encode()
        if sha(prompts[arm].encode() + b"\0" + schema_bytes) != h3["arms"][arm]["binding_sha256"]:
            raise GateRejected("H3_LIVE_PROMPT_SCHEMA_MISMATCH:" + arm)
    validate_o3_and_replay(frozen, paths)
    public_tasks, assertions = {}, {}
    archive_path = paths[frozen["archive"]]
    # This separately recorded delivery seal must match the already hash-bound file.
    if sha(archive_path.read_bytes()) != frozen["sealed_archive_sha256"] or frozen["sealed_archive_sha256"] != WP2_SEAL_SHA256:
        raise GateRejected("DELIVERY_SEAL_MISMATCH")
    with zipfile.ZipFile(archive_path) as archive:
        names = archive.namelist()
        if len(names) != len(set(names)):
            raise GateRejected("DUPLICATE_ARCHIVE_MEMBERS")
        for task in sorted(selected):
            matches = [name for name in names if PurePosixPath(name).name == "TASK.md" and PurePosixPath(name).parent.name == task]
            if len(matches) != 1:
                raise GateRejected("TASK_MEMBER_NOT_UNIQUE")
            task_path = PurePosixPath(matches[0])
            verifier = (task_path.parent / "verifier" / "behavior.rs").as_posix()
            public_tasks[task] = archive.read(matches[0]).decode("utf-8")
            assertions[task] = "\n#[cfg(test)]\nmod wp2 {\n" + archive.read(verifier).decode("utf-8") + "\n}\n"
    policy = json.loads(paths[frozen["policy"]].read_bytes())
    if not isinstance(policy.get("component_modules"), list) or not policy["component_modules"]:
        raise GateRejected("EXPLICIT_COMMON_COMPONENT_POLICY_REQUIRED")
    corpus = {}
    import tomllib
    for size in frozen["sizes"]:
        files = {relative: paths[label].read_bytes() for relative, label in frozen["corpus"][size].items()}
        manifest = tomllib.loads(files["alva.toml"].decode())
        if set(files) != {"alva.toml", *manifest["modules"].values()}:
            raise GateRejected("CORPUS_SOURCE_SET_MISMATCH")
        if not set(policy["component_modules"]) <= set(manifest["modules"]):
            raise GateRejected("POLICY_MODULE_NOT_IN_CORPUS")
        for relative in files:
            path = PurePosixPath(relative)
            if path.is_absolute() or ".." in path.parts or "\\" in relative or ":" in relative:
                raise GateRejected("INVALID_CORPUS_RELATIVE_PATH")
        corpus[size] = files
    return {"frozen": frozen, "paths": paths, "schedule": schedule, "prompts": prompts,
            "public_tasks": public_tasks, "assertions": assertions, "policy": policy, "corpus": corpus,
            "freeze_sha256": expected_freeze_sha256}


def execute_registered(validated, receipts_path, ledger_path, *, transport=None):
    """Production assembly; transport injection supports offline integration."""
    from integrations.benchmark_runtime_v2.sandbox import SDK
    from integrations.codex.maintenance_host import AgentProcess, project_source_loader
    from replay_s1 import RecordedEvaluator
    from shared_pipeline import CompilerDrafts, SharedHost
    from tool_service import ToolService
    from local_scheduler import Limits, Scheduler
    from provider_transport import HTTPTransport
    import tokenizers
    frozen, paths = validated["frozen"], validated["paths"]
    # Host/sandbox Python is part of the evaluated runner, not just its binary.
    pinned = {paths[label] for label in frozen["code_files"]}
    loaded = {Path(module.__file__).resolve() for name, module in sys.modules.items()
              if name.startswith("integrations.") and getattr(module, "__file__", None)}
    if not loaded <= pinned:
        raise GateRejected("HOST_OR_SANDBOX_CODE_NOT_PINNED")
    # Check again immediately before any provider call can be constructed.
    gates = read_gates(paths[frozen["gates"]])
    if sha(paths[frozen["gates"]].read_bytes()) != frozen["files"][frozen["gates"]]["sha256"]:
        raise GateRejected("GATE_CHANGED_AFTER_VALIDATION")
    if sys.platform != "linux":
        raise GateRejected("REGISTERED_EXECUTION_REQUIRES_LINUX")
    if sha(str(Path(ledger_path).resolve()).encode()) != gates["H7"]["ledger_path_sha256"]:
        raise GateRejected("STUDY_LEDGER_PATH_NOT_BOUND_BY_H7")
    ledger = StudyLedger(ledger_path, gates["H7"]["ledger_id"])
    if ledger.available() > gates["H7"]["remaining_tokens"]:
        raise GateRejected("STUDY_LEDGER_OLDER_THAN_H7")
    runtime = paths[frozen["python_dependencies"]]
    if not Path(tokenizers.__file__).resolve().is_relative_to(runtime):
        raise GateRejected("TOKENIZER_RUNTIME_NOT_PINNED")
    tokenizer = tokenizers.Tokenizer.from_file(str(paths[frozen["tokenizer"]]))
    binary = paths[frozen["binary"]]
    sdk = SDK(binary, paths[frozen["toolchain"]], paths[frozen["registry"]])
    compiler = CompilerDrafts(binary)
    if transport is None:
        credential = credential_from_env(frozen["credential_env"])
        if not credential:
            raise GateRejected("CREDENTIAL_ENV_MISSING")
        transport = HTTPTransport(frozen["endpoint"], credential)
    class IsolatedService:
        def __init__(self, inner, temporary):
            self.inner, self.temporary = inner, temporary
            self.tokenize = lambda text: tokenizer.encode(text, add_special_tokens=False).ids
            self.records = []
        def call(self, name, arguments):
            before = self.inner.host.work["evaluation_seconds"]
            content = self.inner.call(name, arguments)
            envelope = json.loads(content) if content.startswith("{") else {}
            self.records.append({"name": name, "reply_bytes": len(content.encode()),
                                 "reply_tokens": len(self.tokenize(content)),
                                 "evaluation_seconds": self.inner.host.work["evaluation_seconds"] - before})
            return {"content": content, "status": envelope.get("status"), "conflict": self.inner.last_conflict,
                    "terminal": self.inner.finished}
        def receipt(self):
            host = self.inner.host
            return {"tools": self.records, "exploration_revision": self.inner._baseline_revision,
                    "verification_receipt": getattr(host.evaluator, "last_receipt", None)}
        def __getattr__(self, name):
            return getattr(self.inner, name)
        def close(self):
            try:
                self.inner.close()
            finally:
                self.temporary.cleanup()
    def factory(entry):
        temporary = tempfile.TemporaryDirectory(prefix="scale01-registered-")
        host = None
        try:
            project = Path(temporary.name)
            for relative, data in validated["corpus"][entry["size"]].items():
                destination = project / relative
                destination.parent.mkdir(parents=True, exist_ok=True)
                destination.write_bytes(data)
            evaluator = RecordedEvaluator(sdk, "scale01", assertions=validated["assertions"][entry["task"]])
            host = SharedHost(lambda: AgentProcess(binary), project / "alva.toml", validated["policy"],
                              project_source_loader(project / "alva.toml"), evaluator, projection="compact_multiline")
            inner = ToolService(entry["arm"], host, compiler, validated["corpus"][entry["size"]])
            return IsolatedService(inner, temporary)
        except Exception:
            if host is not None:
                host.close()
            temporary.cleanup()
            raise
    with Path(receipts_path).open("x", encoding="utf-8") as output:
        def sink(record):
            record["freeze_sha256"] = validated["freeze_sha256"]
            output.write(json.dumps(record) + "\n")
            output.flush()
            os.fsync(output.fileno())
        return Scheduler().run(validated["schedule"], factory, transport, validated["prompts"],
                               validated["public_tasks"], Limits(**frozen["limits"]), frozen["api_parameters"],
                               sink=sink, ledger=ledger, stage=frozen["stage"],
                               registration=validated["freeze_sha256"], reservation=FLASH_INPUT_BOUND +
                               frozen["api_parameters"]["max_tokens"])


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--freeze", type=Path, required=True)
    parser.add_argument("--freeze-sha256", required=True)
    parser.add_argument("--gates", type=Path, required=True)
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--receipts", type=Path)
    parser.add_argument("--study-ledger", type=Path)
    args = parser.parse_args(argv)
    try:
        validated = validate_run(args.freeze, args.freeze_sha256, args.gates)
        if args.dry_run:
            print(json.dumps({"status": "VALIDATED_DRY_RUN", "http_requests": 0,
                              "slots": len(validated["schedule"]),
                              "tool_counts": {arm: len(schemas(arm)) for arm in ("T0", "T1", "N")}}))
            return 0
        if args.receipts is None or args.study_ledger is None:
            raise GateRejected("PRIVATE_RECEIPTS_AND_EXISTING_STUDY_LEDGER_REQUIRED")
        rows = execute_registered(validated, args.receipts, args.study_ledger)
        print(json.dumps({"slots_recorded": len(rows), "status": "UNKNOWN" if any(row["status"] == "UNKNOWN" for row in rows) else "RECORDED"}))
        return 1 if any(row["status"] == "UNKNOWN" for row in rows) else 0
    except (GateRejected, LedgerHold) as error:
        print(json.dumps({"status": "REJECTED", "reason": str(error)}), file=sys.stderr)
        return 2
    except (KeyError, ValueError, OSError, zipfile.BadZipFile):
        # Avoid disclosing task text, credentials or provider bodies in CLI errors.
        print(json.dumps({"status": "REJECTED", "reason": "REGISTRATION_OR_GATE_REJECTED"}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
