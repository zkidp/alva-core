"""Synthetic offline fixtures only; never override the real study's STOP gate."""
import contextlib
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile

import run_registered as runner
from tool_service import schemas


class RegisteredEntryTests(unittest.TestCase):
    def setUp(self):
        self.patches = contextlib.ExitStack()
        self.addCleanup(self.patches.close)
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.gate = self.root / "MODEL-GATE.json"
        self.gate.write_text(json.dumps({"study": "SCALE-01", "WP4": {"status": "STOP"}, "WP5": {"status": "NOT_RUN"}}))

    def tearDown(self):
        self.tmp.cleanup()

    def enterContext(self, context):
        return self.patches.enter_context(context)

    def fixture(self):
        review = self.root / "H4-INDEPENDENT-REVIEW.md"
        review.write_bytes(b"Synthetic accepted review")
        self.gate.write_text(json.dumps({"study": "SCALE-01", "WP4": {"status": "PASS", "report": review.name,
            "reviewed_runner": runner.H3_RUNNER_COMMIT, "report_sha256": runner.sha(review.read_bytes())},
            "WP5": {"status": "TERMINATED_INSTRUMENT_UNUSABLE", "decision": "O2-DECISIONS.json"},
            "H7": {"status": "PASS", "ledger_id": "synthetic", "reported_total_tokens_spent": 0,
                   "remaining_tokens": runner.CAP, "o2_sha256": runner.O2_SHA256,
                   "ledger_path_sha256": runner.sha(str(self.root / "ledger.db").encode())}}))
        files = {}
        def add(label, data=None, path=None):
            path = Path(path) if path else self.root / label
            if data is not None:
                path.write_bytes(data)
            files[label] = {"path": str(path), "sha256": runner.sha(path.read_bytes())}
            return label
        add("gates", path=self.gate)
        tasks = ["SYNTHETIC", "SYNTHETIC2", "SYNTHETIC3"]
        self.enterContext(patch.object(runner, "WP6_PILOTS", set(tasks)))
        add("schedule", json.dumps(runner.make_schedule(tasks, ["S1", "S4"], 2, runner.WP6_SEED)).encode())
        add("draw", json.dumps({"draw": {task: {"pilot": task, "formal": [task]} for task in tasks}}).encode())
        add("schemas", json.dumps({arm: schemas(arm) for arm in ("T0", "T1", "N")}).encode())
        add("policy", b'{"component_modules":["core"]}')
        add("language", b"Synthetic public grammar")
        add("binary", b"Synthetic non-executable compiler")
        self.enterContext(patch.object(runner, "H3_COMPILER_SHA256", files["binary"]["sha256"]))
        add("o3", b"Synthetic O3 decision")
        self.enterContext(patch.object(runner, "O3_PATH", self.root / "o3"))
        self.enterContext(patch.object(runner, "O3_SHA256", files["o3"]["sha256"]))
        add("tokenizer", b"Synthetic tokenizer fixture")
        add("common", b"Synthetic common instructions\n")
        for arm in ("T0", "T1", "N"):
            add(arm, ("Synthetic " + arm + " prompt\n").encode())
        h3 = {"interface": "runner/tool_service.py:schemas", "tokenizer_sha256": files["tokenizer"]["sha256"],
              "arms": {}}
        for arm in ("T0", "T1", "N"):
            system = (self.root / "common").read_bytes() + b"\n" + (self.root / arm).read_bytes()
            schema = json.dumps(schemas(arm), ensure_ascii=False, separators=(",", ":")).encode()
            h3["arms"][arm] = {"binding_sha256": runner.sha(system + b"\0" + schema)}
        add("h3_prompts", json.dumps(h3).encode())
        self.enterContext(patch.object(runner, "H3_PATH", self.root / "h3_prompts"))
        self.enterContext(patch.object(runner, "H3_SHA256", files["h3_prompts"]["sha256"]))
        add("h3_replay", json.dumps({"compiler_sha256": runner.H3_COMPILER_SHA256,
            "runner_commit": runner.H3_RUNNER_COMMIT, "binding_sha256": runner.H3_SHA256,
            "repaired_h3_receipt_sha256": runner.H3_REPLAY_RECEIPTS_SHA256,
            "published_revision_matches_h1": 180, "published_revision_matches_original_h3": 180,
            "generation_calls": 0}).encode())
        add("manifest", b'[project]\nname="synthetic"\n[modules]\ncore="core.alva"\n')
        add("source", b'module core version "1";\nfn x() -> i64 { 1 }\n')
        archive = self.root / "sealed.zip"
        with zipfile.ZipFile(archive, "w") as output:
            for task in tasks:
                output.writestr(f"delivery/{task}/TASK.md", "PUBLIC_SYNTHETIC_TASK")
                output.writestr(f"delivery/{task}/verifier/behavior.rs", "HIDDEN_SYNTHETIC_ASSERTION")
        add("archive", path=archive)
        self.enterContext(patch.object(runner, "WP2_SEAL_SHA256", files["archive"]["sha256"]))
        code_files = [add("code_" + str(index), path=path) for index, path in enumerate(sorted(runner.HERE.glob("*.py")))]
        trees = {}
        for label in ("toolchain", "registry", "python_dependencies"):
            path = self.root / label
            path.mkdir(exist_ok=True)
            trees[label] = {"path": str(path), "sha256": runner.tree_hash(path)}
        self.frozen = {"study": "SCALE-01", "status": "FROZEN", "stage": "WP6", "files": files, "trees": trees,
            **{key: key for key in ("gates", "schedule", "draw", "archive", "schemas", "h3_prompts", "policy", "language",
                                    "binary", "tokenizer", "toolchain", "registry", "python_dependencies",
                                    "o3", "h3_replay")},
            "code_files": code_files, "python_version": sys.version,
            "api_parameters": {"model": "deepseek-flash", "thinking": {"type": "enabled"}, "reasoning_effort": "low", "stream": False, "max_tokens": 8192},
            "credential_env": "SYNTHETIC_NEVER_READ_KEY", "endpoint": "https://api.deepseek.com/chat/completions",
            "ledger_id": "synthetic", "reservation_input_tokens": runner.FLASH_INPUT_BOUND,
            "limits": runner.WP6_LIMITS, "core_commit": runner.H3_CORE_COMMIT,
            "repetitions": 2, "sizes": ["S1", "S4"], "schedule_seed": runner.WP6_SEED,
            "prompts": {arm: ["common", arm] for arm in ("T0", "T1", "N")},
            "sealed_archive_sha256": runner.sha(archive.read_bytes()),
            "corpus": {size: {"alva.toml": "manifest", "core.alva": "source"} for size in ("S1", "S4")}}
        return self.write_freeze()

    def write_freeze(self):
        path = self.root / "FREEZE.json"
        path.write_text(json.dumps(self.frozen))
        return path, runner.sha(path.read_bytes())

    def test_stop_gate_precedes_nonexistent_manifest_archive_env_and_transport(self):
        for stage4, stage5 in (("STOP", "NOT_RUN"), ("PASS", "NOT_RUN")):
            self.gate.write_text(json.dumps({"study": "SCALE-01", "WP4": {"status": stage4}, "WP5": {"status": stage5}}))
            with patch.object(runner, "CURRENT_GATE", self.gate), patch.object(runner, "credential_from_env", side_effect=AssertionError("credential read")), patch.object(runner.zipfile, "ZipFile", side_effect=AssertionError("archive opened")), contextlib.redirect_stderr(io.StringIO()):
                result = runner.main(["--freeze", str(self.root / "absent.json"), "--freeze-sha256", "0" * 64,
                                      "--gates", str(self.gate), "--dry-run"])
            self.assertEqual(result, 2)

    def test_alternate_pass_json_cannot_override_current_stop_gate(self):
        alternate = self.root / "alternate.json"
        alternate.write_text(json.dumps({"study": "SCALE-01", "WP4": {"status": "PASS"}, "WP5": {"status": "PASS"}}))
        with patch.object(runner, "CURRENT_GATE", self.gate):
            with self.assertRaises(runner.GateRejected):
                runner.validate_run(self.root / "absent", "0" * 64, alternate)

    def test_synthetic_pass_dry_run_never_assembles_service_or_reads_key(self):
        freeze, digest = self.fixture()
        stdout = io.StringIO()
        with patch.object(runner, "CURRENT_GATE", self.gate), patch.object(runner, "execute_registered", side_effect=AssertionError("runtime assembled")), patch.object(runner, "credential_from_env", side_effect=AssertionError("credential read")), contextlib.redirect_stdout(stdout):
            result = runner.main(["--freeze", str(freeze), "--freeze-sha256", digest, "--gates", str(self.gate), "--dry-run"])
        self.assertEqual(result, 0)
        response = json.loads(stdout.getvalue())
        self.assertEqual(response["http_requests"], 0)
        self.assertEqual(response["slots"], 36)
        self.assertNotIn("HIDDEN", stdout.getvalue())

    def test_task_and_hidden_verifier_remain_separate_in_validated_inputs(self):
        freeze, digest = self.fixture()
        with patch.object(runner, "CURRENT_GATE", self.gate):
            validated = runner.validate_run(freeze, digest, self.gate)
        self.assertEqual(validated["public_tasks"]["SYNTHETIC"], "PUBLIC_SYNTHETIC_TASK")
        self.assertIn("HIDDEN_SYNTHETIC_ASSERTION", validated["assertions"]["SYNTHETIC"])
        self.assertNotIn("HIDDEN", "".join(validated["prompts"].values()))

    def test_changed_frozen_input_and_unfrozen_stage_are_rejected(self):
        freeze, digest = self.fixture()
        (self.root / "source").write_bytes(b"modified")
        with patch.object(runner, "CURRENT_GATE", self.gate), self.assertRaises(runner.GateRejected):
            runner.validate_run(freeze, digest, self.gate)
        (self.root / "source").write_bytes(b'module core version "1";\nfn x() -> i64 { 1 }\n')
        self.frozen["status"] = "DRAFT"
        freeze, digest = self.write_freeze()
        with patch.object(runner, "CURRENT_GATE", self.gate), self.assertRaisesRegex(runner.GateRejected, "REGISTERED_FROZEN"):
            runner.validate_run(freeze, digest, self.gate)

    def test_h7_is_required_even_with_verified_o2_terminal_status(self):
        self.fixture()
        gate = json.loads(self.gate.read_bytes())
        gate["H7"] = {"status": "NOT_RUN"}
        self.gate.write_text(json.dumps(gate))
        with patch.object(runner, "CURRENT_GATE", self.gate), self.assertRaisesRegex(runner.GateRejected, "H7_NOT_CONFIRMED"):
            runner.read_gates(self.gate)

    def test_auditor_o2_h7_gate_attacks(self):
        self.fixture()
        initial = self.gate.read_bytes()
        cases = [
            ("WP5", {"status": "PASS"}, "WP5_O2_TERMINATION_NOT_BOUND"),
            ("WP5", {"extra": True}, "WP5_O2_TERMINATION_NOT_BOUND"),
            ("WP4", {"status": "BLOCKED"}, "WP4_NOT_PASS"),
            ("H7", {"reported_total_tokens_spent": runner.CAP, "remaining_tokens": 0}, "H7_NOT_CONFIRMED"),
            ("H7", {"reported_total_tokens_spent": 5}, "H7_NOT_CONFIRMED"),
            ("H7", {"reported_total_tokens_spent": True, "remaining_tokens": runner.CAP - 1}, "H7_NOT_CONFIRMED"),
            ("H7", {"o2_sha256": "0" * 64}, "H7_NOT_CONFIRMED"),
        ]
        with patch.object(runner, "CURRENT_GATE", self.gate):
            runner.read_gates(self.gate)
            for stage, update, reason in cases:
                with self.subTest(stage=stage, update=update):
                    gate = json.loads(initial)
                    gate[stage].update(update)
                    self.gate.write_text(json.dumps(gate))
                    with self.assertRaisesRegex(runner.GateRejected, reason):
                        runner.read_gates(self.gate)

    def test_auditor_runtime_binding_attacks(self):
        cases = (
            ("N", "H3_LIVE_PROMPT_SCHEMA_MISMATCH:N"),
            ("schema", "RUNTIME_SCHEMA_FREEZE_MISMATCH"),
            ("interface", "H3_INTERFACE_OR_TOKENIZER_MISMATCH"),
            ("h3_prompts", "H3_MANIFEST_NOT_BOUND"),
            ("tokenizer", "H3_INTERFACE_OR_TOKENIZER_MISMATCH"),
            ("reservation", "CONSERVATIVE_INPUT_BOUND_NOT_BOUND"),
            ("o3", "O3_GIT_BLOB_NOT_BOUND"),
            ("binary", "H3_OFFICIAL_REPLAY_NOT_BOUND"),
        )
        for attack, reason in cases:
            with self.subTest(attack=attack):
                self.fixture()
                with contextlib.ExitStack() as stack:
                    if attack == "reservation":
                        self.frozen["reservation_input_tokens"] -= 1
                    elif attack == "schema":
                        def drift(arm):
                            schema = schemas(arm)
                            schema[0]["function"]["description"] += " altered"
                            return schema
                        stack.enter_context(patch.object(runner, "schemas", drift))
                    else:
                        label = "h3_prompts" if attack == "interface" else attack
                        path = self.root / label
                        data = path.read_bytes()
                        if attack == "interface":
                            manifest = json.loads(data)
                            manifest["interface"] = "runner/local_tool_service.py:schemas"
                            data = json.dumps(manifest).encode()
                            stack.enter_context(patch.object(runner, "H3_SHA256", runner.sha(data)))
                        else:
                            data += b" "
                        path.write_bytes(data)
                        self.frozen["files"][label]["sha256"] = runner.sha(data)
                    path, digest = self.write_freeze()
                    stack.enter_context(patch.object(runner, "CURRENT_GATE", self.gate))
                    with self.assertRaisesRegex(runner.GateRejected, reason):
                        runner.validate_run(path, digest, self.gate)


if __name__ == "__main__":
    unittest.main()
