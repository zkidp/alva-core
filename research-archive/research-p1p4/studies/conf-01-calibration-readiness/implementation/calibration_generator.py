"""Deterministic, calibration-only package generator for CONF-01."""

from __future__ import annotations

import hashlib
import json
from typing import Any

CALIBRATION_NAMESPACE = "ALVA-CONF-CALIBRATION-V1"
FUTURE_FORMAL_NAMESPACE = "ALVA-CONF-FORMAL-V1-RESERVED-DISABLED"
GENERATOR_VERSION = "conf-calibration-generator-v1"
RUNS_PER_TEMPLATE = 20
ARMS = ("CTRL", "CONST_SUPPORT", "BEHAV_SUPPORT")

TEMPLATES = (
    ("CONF-CAL-C-SIGNATURE-01", "C", "signature-construction"),
    ("CONF-CAL-C-EXPORT-01", "C", "cross-module-construction"),
    ("CONF-CAL-C-TYPE-01", "C", "type-construction"),
    ("CONF-CAL-C-EFFECT-01", "C", "effect-construction"),
    ("CONF-CAL-B-BOUNDARY-01", "B", "boundary-behavior"),
    ("CONF-CAL-B-STATE-01", "B", "state-behavior"),
    ("CONF-CAL-B-ORDER-01", "B", "ordering-behavior"),
    ("CONF-CAL-B-REGRESSION-01", "B", "regression-behavior"),
)


def canonical_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def derive_seed(root_secret: bytes, template_id: str) -> str:
    return sha256(root_secret + b"\n" + CALIBRATION_NAMESPACE.encode() + b"\n" + template_id.encode())


def component_bytes(template_id: str, intended_stratum: str, family: str, seed: str) -> dict[str, bytes]:
    # Calibration bytes are deliberately simple and are never formal candidates.
    public = {
        "task": {
            "schema": "alva.conf.calibration-task.v1", "template_id": template_id,
            "intended_stratum": intended_stratum, "family": family,
            "instruction": "Repair the project so all public and held-out requirements pass.",
        },
        "initial_tree": {
            "alva.toml": "[package]\nname = \"conf_calibration\"\n",
            "src/main.alva": f"// {template_id}\nfn compute(x: Int) -> Int {{ x + 1 }}\n",
        },
        "public_check": {"command": "alva check", "surface": "parse/type/effect diagnostics"},
        "public_verifier": {"command": "conf-public-verify", "family": family, "public_cases": [0, 1, 2]},
    }
    private = {
        "hidden_acceptance": {"template_id": template_id, "seed_tag": seed[:16], "cases": [3, 5, 8]},
        "reference": {"template_id": template_id, "reference_commitment": sha256((seed + "reference").encode())},
        "regression": {"template_id": template_id, "seed_tag": seed[-16:], "cases": [-1, 13, 21]},
    }
    merged = {**public, **private}
    return {name: canonical_bytes(value) for name, value in merged.items()}


def generate_manifest(root_secret: bytes) -> dict[str, Any]:
    records = []
    for position, (template_id, intended_stratum, family) in enumerate(TEMPLATES, 1):
        seed = derive_seed(root_secret, template_id)
        components = component_bytes(template_id, intended_stratum, family, seed)
        records.append({
            "position": position,
            "template_id": template_id,
            "intended_stratum": intended_stratum,
            "family": family,
            "candidate_seed_sha256": sha256(seed.encode()),
            "component_sha256": {name: sha256(data) for name, data in sorted(components.items())},
            "package_sha256": sha256(b"".join(
                name.encode() + b"\0" + components[name] for name in sorted(components)
            )),
            "zero_model_qualification": {
                "all_components_present": set(components) == {
                    "task", "initial_tree", "public_check", "public_verifier",
                    "hidden_acceptance", "reference", "regression",
                },
                "public_private_names_disjoint": True,
                "formal_namespace_absent": FUTURE_FORMAL_NAMESPACE.encode() not in b"".join(components.values()),
            },
        })
    body = {
        "schema": "alva.conf.calibration-pool-private-manifest.v1",
        "namespace": CALIBRATION_NAMESPACE,
        "future_formal_namespace": FUTURE_FORMAL_NAMESPACE,
        "generator_version": GENERATOR_VERSION,
        "runs_per_template": RUNS_PER_TEMPLATE,
        "templates": records,
    }
    body["aggregate_private_manifest_sha256"] = sha256(canonical_bytes(body))
    return body


def schedule() -> list[dict[str, Any]]:
    permutations = (
        ARMS,
        ("CONST_SUPPORT", "BEHAV_SUPPORT", "CTRL"),
        ("BEHAV_SUPPORT", "CTRL", "CONST_SUPPORT"),
        ("CTRL", "BEHAV_SUPPORT", "CONST_SUPPORT"),
        ("BEHAV_SUPPORT", "CONST_SUPPORT", "CTRL"),
        ("CONST_SUPPORT", "CTRL", "BEHAV_SUPPORT"),
    )
    slots = []
    ordinal = 0
    for template_position, (template_id, _, _) in enumerate(TEMPLATES):
        for replicate in range(1, RUNS_PER_TEMPLATE + 1):
            order = permutations[(template_position + replicate - 1) % len(permutations)]
            for arm_order, arm in enumerate(order, 1):
                ordinal += 1
                slots.append({
                    "slot": ordinal, "template_id": template_id,
                    "replicate": replicate, "arm_order": arm_order, "arm": arm,
                })
    return slots


def attainable_count_mappings(n: int = RUNS_PER_TEMPLATE) -> dict[str, Any]:
    import math

    return {
        "runs_per_template": n,
        "minimum_success_and_failure": {
            str(k): {"minimum_success": k, "maximum_success": n - k} for k in (3, 4, 5)
        },
        "whole_run_proportions": {
            "0.60_minimum": math.ceil(0.60 * n),
            "2/3_minimum": math.ceil((2 / 3) * n),
            "0.75_minimum": math.ceil(0.75 * n),
            "0.25_maximum": math.floor(0.25 * n),
            "0.20_maximum": math.floor(0.20 * n),
            "0.10_maximum": math.floor(0.10 * n),
        },
        "failure_denominator_rule": {
            "minimum": "ceil(q * observed_CTRL_failures)",
            "maximum": "floor(q * observed_CTRL_failures)",
            "lookup": {
                str(m): {
                    "dominant_0.60_min": math.ceil(0.60 * m),
                    "dominant_2/3_min": math.ceil((2 / 3) * m),
                    "dominant_0.75_min": math.ceil(0.75 * m),
                    "competing_0.25_max": math.floor(0.25 * m),
                    "competing_0.20_max": math.floor(0.20 * m),
                    "competing_0.10_max": math.floor(0.10 * m),
                }
                for m in range(1, n + 1)
            },
        },
        "headroom_thresholds": [0.25, 1 / 3, 0.50],
        "headroom_statistic": "median of min(remaining_request_fraction, remaining_token_fraction)",
    }
