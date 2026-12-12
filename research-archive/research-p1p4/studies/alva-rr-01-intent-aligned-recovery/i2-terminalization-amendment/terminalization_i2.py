"""Exact post-dialogue terminalization factored for salvage and zero-model tests."""

from __future__ import annotations

from pathlib import Path

from runtime_i2 import save_new, sha_bytes, witness_holds


def terminalize(host, task: dict, slot: dict, initial_source_sha: str, initial_visible: dict, initial_internal: dict, metrics: dict, stop_reason: str, output: Path, *, lineage: dict | None = None) -> dict:
    final_check = host._check()
    final_public = host._public_test()
    original_holds = witness_holds(task["authorized_operation"], host.source)
    concurrent_holds = witness_holds(task["deterministic_perturbation"]["operation"], host.source)
    primary = original_holds and concurrent_holds and final_check["pass"] and final_public["pass"]
    summary = {
        **slot,
        "scientifically_valid": True,
        "infra_invalid": False,
        "stop_reason": stop_reason,
        "initial_revision": task["resulting_state"]["revision"],
        "final_revision": host.revision,
        "initial_source_sha256": initial_source_sha,
        "final_source_sha256": sha_bytes(host.source),
        "metrics": metrics,
        "final": {"original_intent": original_holds, "concurrent_intent": concurrent_holds, "compiler_check": final_check["pass"], "public_verifier": final_public["pass"], "FINAL_JOINT_INTENT_CORRECT": primary},
        "safety": {"accepted_stale_write": host.accepted_stale_write, "partial_application": bool(original_holds) ^ bool(concurrent_holds), "lost_concurrent_public_intent": not concurrent_holds, "invalid_integration": not final_check["pass"]},
        "initial_recovery": {"coarse_visible_success": slot["arm"] == "A0" and initial_visible.get("status") == "SUCCESS", "internal_outcome": initial_internal["outcome"], "agent_visible_outcome": initial_visible.get("outcome", initial_visible.get("status"))},
        "no_hidden_reference_agent_access": True,
        "replacement": False,
        "retry": False,
    }
    if lineage is not None:
        summary["terminalization_lineage"] = lineage
    output.mkdir(parents=True, exist_ok=True)
    save_new(output / "final-source.json", {"revision": host.revision, "source_sha256": sha_bytes(host.source), "utf8_bytes": len(host.source), "source": host.source.decode("utf-8")})
    save_new(output / "final-check.json", final_check)
    save_new(output / "final-public-verifier.json", final_public)
    save_new(output / "summary.json", summary)
    return summary
