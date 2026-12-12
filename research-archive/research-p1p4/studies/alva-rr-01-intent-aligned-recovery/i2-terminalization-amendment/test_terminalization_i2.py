"""Zero-model terminalization coverage for all frozen stop classes."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

from runtime_i2 import Host, RR005, sha_bytes
from terminalization_i2 import terminalize


class TerminalizationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.task = json.loads((RR005 / "REACHABILITY-QUALIFICATION.json").read_text(encoding="utf-8"))["population"][0]
        cls.pair = json.loads((RR005 / "ZERO-MODEL-PAIR-EQUIVALENCE.json").read_text(encoding="utf-8"))["pairs"][0]
        cls.slot = {"slot": 1, "task_id": cls.task["task_id"], "arm": "A0", "operation_family": cls.task["operation_family"], "recovery_state_class": cls.task["recovery_state_class"], "variant": cls.task["variant"], "replacement": False}

    def test_all_terminal_classes_write_complete_bundle(self) -> None:
        stops = ("MODEL_FINISHED", "MODEL_STOP", "REQUEST_CAP", "TOOL_CAP", "WALL_CAP", "CONFLICT_TAIL_STOP", "ORDINARY_FAILURE")
        with tempfile.TemporaryDirectory(prefix="rr01-i2-terminal-") as temp:
            root = Path(temp)
            for stop in stops:
                host = Host(self.task, "A0", root / stop / "workspace", root / stop / "evidence")
                metrics = {"generation_requests": 0, "input_token_calls": 0, "model_tool_calls": 0, "tool_counts": {}, "post_recovery_actions": 0, "recovery_reattempts": 0, "actual_input_tokens": 0, "actual_cached_input_tokens": 0, "actual_output_tokens": 0, "actual_total_tokens": 0, "wall_seconds": 0.0, "ordinary_tool_errors": 1 if stop == "ORDINARY_FAILURE" else 0}
                output = root / stop / "terminal"
                terminalize(host, self.task, self.slot, sha_bytes(host.source), self.pair["a0_response"], self.pair["a1_response"], metrics, stop, output)
                self.assertEqual({p.name for p in output.iterdir()}, {"final-source.json", "final-check.json", "final-public-verifier.json", "summary.json"})

    def test_synthetic_archived_trajectory_replays(self) -> None:
        with tempfile.TemporaryDirectory(prefix="rr01-i2-replay-") as temp:
            root = Path(temp)
            host = Host(self.task, "A0", root / "workspace", root / "evidence")
            source = host.source
            revision = host.revision
            record = {"revision_after": revision, "source_sha256_after": sha_bytes(source), "terminal": "MODEL_STOP"}
            archived = root / "archive"
            archived.mkdir()
            (archived / "main.alva").write_bytes(source)
            (archived / "record.json").write_text(json.dumps(record), encoding="utf-8")
            restored = (archived / "main.alva").read_bytes()
            host.source = restored
            host.path.write_bytes(restored)
            host.revision = record["revision_after"]
            terminalize(host, self.task, self.slot, sha_bytes(source), self.pair["a0_response"], self.pair["a1_response"], {"generation_requests": 0, "input_token_calls": 0, "model_tool_calls": 0, "tool_counts": {}, "post_recovery_actions": 0, "recovery_reattempts": 0, "actual_input_tokens": 0, "actual_cached_input_tokens": 0, "actual_output_tokens": 0, "actual_total_tokens": 0, "wall_seconds": None, "wall_seconds_status": "SYNTHETIC_ARCHIVE", "ordinary_tool_errors": 0}, record["terminal"], root / "terminal")
            self.assertTrue((root / "terminal" / "summary.json").is_file())


if __name__ == "__main__":
    unittest.main()
