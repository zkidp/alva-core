"""Research-only zero-model prototype for P3-05 behavioral feedback delivery."""
from __future__ import annotations

import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys


HERE = Path(__file__).resolve().parent


def canonical(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def run_verifier(verifier: Path, source: Path):
    completed = subprocess.run(
        [sys.executable, "-B", str(verifier), str(source)],
        capture_output=True,
        text=True,
        timeout=20,
    )
    if completed.returncode not in (0, 1):
        return {"status": "ERROR", "events": [], "runner_returncode": completed.returncode}
    return json.loads(completed.stdout)


def compact_closure(raw):
    """Derive only public facts already present in the public verifier event stream."""
    events = raw["events"]
    failed = [event for event in events if event["status"] != "PASS"]
    summary = {
        "status": raw["status"],
        "passed_count": sum(event["status"] == "PASS" for event in events),
        "total_count": len(events),
        "failed_probe_ids": [event["probe_id"] for event in failed],
        "public_failure_codes": [event["failure_code"] for event in failed],
        "facts": [
            {"probe_id": event["probe_id"], "expected": event["expected"], "actual": event["actual"]}
            for event in failed
        ],
    }
    return summary


def provenance(raw, compact):
    events = {event["probe_id"]: event for event in raw["events"]}
    rows = [
        {"compact_field": "status", "public_evidence": "$.status"},
        {"compact_field": "passed_count", "public_evidence": "count($.events[?status=PASS])"},
        {"compact_field": "total_count", "public_evidence": "count($.events)"},
    ]
    for probe_id in compact["failed_probe_ids"]:
        event = events[probe_id]
        rows.extend([
            {"compact_field": f"failed_probe_ids[{probe_id}]", "public_evidence": f"$.events[{probe_id}].status={event['status']}"},
            {"compact_field": f"public_failure_codes[{probe_id}]", "public_evidence": f"$.events[{probe_id}].failure_code={event['failure_code']}"},
            {"compact_field": f"facts[{probe_id}]", "public_evidence": f"$.events[{probe_id}].expected+actual"},
        ])
    return rows


def load_common_host():
    path = HERE.parent / "p3-03-transparent-transactional-substrate" / "prototype.py"
    spec = importlib.util.spec_from_file_location("p3_03_common_host", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


class FeedbackHost:
    def __init__(self, arm, baseline, workspace, public_verifier, hidden_acceptance, regression):
        if arm not in {"B0", "B1", "B2"}:
            raise ValueError("arm")
        self.arm = arm
        self.public_verifier = Path(public_verifier)
        self.hidden_acceptance = Path(hidden_acceptance)
        self.regression = Path(regression)
        common = load_common_host()
        self.host = common.Host("S0", Path(baseline), Path(workspace), tester=self._test)
        self.automatic_events = []

    @property
    def revision(self):
        return self.host.revision

    @property
    def visible_root(self):
        return self.host.visible_root

    def _test(self, source):
        return {"public": run_verifier(self.public_verifier, source)}

    def final_evaluate(self):
        """Host-only terminal evaluation; never returned through a model-facing tool."""
        return {
            "hidden": run_verifier(self.hidden_acceptance, self.visible_root),
            "regression": run_verifier(self.regression, self.visible_root),
        }

    def dispatch(self, name, args):
        result = self.host.dispatch(name, args)
        accepted = name == "edit_exact" and result.get("accepted_mutation") is True
        check_pass = accepted and result.get("post_edit_check", {}).get("status") == "PASS"
        if self.arm in {"B1", "B2"} and check_pass:
            raw = run_verifier(self.public_verifier, self.visible_root)
            delivered = raw if self.arm == "B1" else compact_closure(raw)
            result["automatic_behavioral_feedback"] = delivered
            self.automatic_events.append({
                "revision": result["revision"],
                "raw_sha256": hashlib.sha256(canonical(raw)).hexdigest(),
                "delivered_sha256": hashlib.sha256(canonical(delivered)).hexdigest(),
            })
        return result
