#!/usr/bin/env python3
"""Model-client-free SS2 arm and transaction binding harness."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
from pathlib import Path
from typing import Any, Callable

from ss2_g1_components import serialize_plain, serialize_repair_payload, serialize_structured


ARMS = ("P", "S", "R")
COMMON_MUTATION_CAPABILITY = ("transactional_text_patch",)
TRANSACTION_LIFECYCLE = ("begin", "stage_text_patch", "check", "commit_or_abort")
TASK_FIELDS = ("TASK_ID", "STRATUM", "TASK_STATEMENT", "WORKSPACE_ROOT", "PROJECT_MANIFEST", "DIAGNOSTIC_PAYLOAD")


class HarnessHold(ValueError):
    pass


def canonical(value: object) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":")).encode()


def arm_contract(arm: str) -> dict[str, Any]:
    if arm not in ARMS:
        raise HarnessHold("HOLD_SS2_UNKNOWN_ARM")
    return {
        "arm": arm,
        "mutation_capabilities": list(COMMON_MUTATION_CAPABILITY),
        "automatic_mutation": False,
        "transaction_lifecycle": list(TRANSACTION_LIFECYCLE),
        "check_path": "COMMON_COMPILER_CHECK",
        "verifier_path": "COMMON_TASK_VERIFIER",
        "termination_rule": "COMMON_BUDGET_OR_VERIFIER_TERMINATION",
    }


def prepare_payload(arm: str, diagnostic: dict[str, Any], generator_inputs: dict[str, Any] | None = None) -> bytes:
    if arm == "P":
        return serialize_plain(diagnostic).encode()
    if arm == "S":
        return serialize_structured(diagnostic)
    if arm == "R":
        if generator_inputs is None:
            raise HarnessHold("HOLD_SS2_REPAIR_INPUT_MISSING")
        return serialize_repair_payload(diagnostic, generator_inputs, [])
    raise HarnessHold("HOLD_SS2_UNKNOWN_ARM")


def render_task_prompt(template: str, values: dict[str, str]) -> str:
    if set(values) != set(TASK_FIELDS):
        raise HarnessHold("HOLD_SS2_TASK_ENVELOPE_FIELDS")
    rendered = template
    for field in TASK_FIELDS:
        marker = "{{" + field + "}}"
        if marker not in rendered or not isinstance(values[field], str) or not values[field].strip():
            raise HarnessHold(f"HOLD_SS2_TASK_ENVELOPE:{field}")
        rendered = rendered.replace(marker, values[field])
    if "{{" in rendered or "}}" in rendered:
        raise HarnessHold("HOLD_SS2_UNRESOLVED_PROMPT_MARKER")
    return rendered


def transactional_text_patch(workspace: Path, relative_path: str, old_text: str, new_text: str, *, agent_invoked: bool, check: Callable[[Path], bool]) -> dict[str, str]:
    if not agent_invoked:
        raise HarnessHold("HOLD_SS2_AUTOMATIC_MUTATION_FORBIDDEN")
    target = (workspace / relative_path).resolve()
    if workspace.resolve() not in target.parents:
        raise HarnessHold("HOLD_SS2_MUTATION_PATH_ESCAPE")
    original = target.read_text(encoding="utf-8")
    if original.count(old_text) != 1:
        raise HarnessHold("HOLD_SS2_TEXT_PATCH_AMBIGUOUS")
    proposed = original.replace(old_text, new_text, 1)
    with tempfile.TemporaryDirectory(dir=workspace) as temp:
        staged = Path(temp) / target.name
        staged.write_text(proposed, encoding="utf-8")
        if not check(staged):
            return {"status": "ABORTED", "before_sha256": hashlib.sha256(original.encode()).hexdigest()}
        os.replace(staged, target)
    return {"status": "COMMITTED", "after_sha256": hashlib.sha256(target.read_bytes()).hexdigest()}
