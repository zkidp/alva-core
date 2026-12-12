"""Research-only recovery outcome contract.

The witness is derived solely from an authorized operation request.  This
module deliberately knows nothing about task oracles, reference patches, or
future correct states.
"""

from __future__ import annotations

from copy import deepcopy
from dataclasses import dataclass
from enum import Enum
import hashlib
import json
from itertools import product
from typing import Any, Iterable


class RecoveryStatus(str, Enum):
    RECOVERY_APPLIED = "RECOVERY_APPLIED"
    RECOVERY_ALREADY_SATISFIED = "RECOVERY_ALREADY_SATISFIED"
    RECOVERY_UNRESOLVED = "RECOVERY_UNRESOLVED"
    RECOVERY_REJECTED = "RECOVERY_REJECTED"
    INFRA_ERROR = "INFRA_ERROR"


class WitnessStatus(str, Enum):
    SATISFIED = "SATISFIED"
    UNSATISFIED = "UNSATISFIED"
    INTENT_NOT_MACHINE_CHECKABLE = "INTENT_NOT_MACHINE_CHECKABLE"
    INVALID_OPERATION = "INVALID_OPERATION"


class Reachability(str, Enum):
    REACHABLE = "REACHABLE"
    UNREACHABLE_UNDER_INTERFACE = "UNREACHABLE_UNDER_INTERFACE"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class RecoveryOutcome:
    status: RecoveryStatus
    witness_status: WitnessStatus
    state_changed: bool
    base_revision: str
    current_revision: str
    resulting_revision: str
    reason: str

    def as_dict(self) -> dict[str, Any]:
        return {
            "status": self.status.value,
            "witness_status": self.witness_status.value,
            "state_changed": self.state_changed,
            "base_revision": self.base_revision,
            "current_revision": self.current_revision,
            "resulting_revision": self.resulting_revision,
            "reason": self.reason,
        }


def canonical_state_hash(state: dict[str, Any]) -> str:
    semantic = {k: v for k, v in state.items() if k != "revision"}
    payload = json.dumps(semantic, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(payload).hexdigest()


def with_revision(state: dict[str, Any]) -> dict[str, Any]:
    result = deepcopy(state)
    result["revision"] = canonical_state_hash(result)
    return result


def _valid_name(value: Any) -> bool:
    return isinstance(value, str) and bool(value) and value.replace("_", "a").isalnum()


def validate_operation(operation: dict[str, Any]) -> tuple[WitnessStatus, str]:
    if not isinstance(operation, dict) or not isinstance(operation.get("kind"), str):
        return WitnessStatus.INVALID_OPERATION, "operation must be an object with string kind"
    args = operation.get("args")
    if not isinstance(args, dict):
        return WitnessStatus.INVALID_OPERATION, "operation args must be an object"
    kind = operation["kind"]
    if kind == "RENAME_ENTITY":
        if not _valid_name(args.get("old")) or not _valid_name(args.get("new")) or not isinstance(args.get("entity_id"), str):
            return WitnessStatus.INVALID_OPERATION, "rename requires valid old/new names and entity_id"
        if args["old"] == args["new"]:
            return WitnessStatus.INVALID_OPERATION, "rename names must differ"
    elif kind == "CHANGE_SIGNATURE":
        if (not _valid_name(args.get("entity")) or not isinstance(args.get("entity_id"), str)
                or not isinstance(args.get("params"), list)):
            return WitnessStatus.INVALID_OPERATION, "signature requires entity, entity_id, and params list"
        if not all(isinstance(p, str) and p for p in args["params"]):
            return WitnessStatus.INVALID_OPERATION, "signature params must be nonempty strings"
        if not isinstance(args.get("returns"), str) or not args["returns"]:
            return WitnessStatus.INVALID_OPERATION, "signature requires returns"
    elif kind == "SET_EFFECT":
        if (not _valid_name(args.get("entity")) or not isinstance(args.get("entity_id"), str)
                or not isinstance(args.get("effect"), str)):
            return WitnessStatus.INVALID_OPERATION, "set-effect requires entity, entity_id, and effect"
    elif kind == "SET_METADATA":
        if not isinstance(args.get("path"), str) or not isinstance(args.get("value"), str):
            return WitnessStatus.INVALID_OPERATION, "metadata requires path and value"
    else:
        return WitnessStatus.INTENT_NOT_MACHINE_CHECKABLE, f"unsupported operation kind: {kind}"
    return WitnessStatus.UNSATISFIED, "operation is valid"


def evaluate_intent(operation: dict[str, Any], state: dict[str, Any]) -> tuple[WitnessStatus, str]:
    validation, reason = validate_operation(operation)
    if validation in {WitnessStatus.INVALID_OPERATION, WitnessStatus.INTENT_NOT_MACHINE_CHECKABLE}:
        return validation, reason
    entities = state.get("entities", {})
    args = operation["args"]
    kind = operation["kind"]
    if kind == "RENAME_ENTITY":
        target = entities.get(args["new"])
        satisfied = args["old"] not in entities and bool(target) and target.get("stable_id") == args["entity_id"]
        return (WitnessStatus.SATISFIED if satisfied else WitnessStatus.UNSATISFIED,
                "new name exists and old name is absent" if satisfied else "rename relation is absent")
    if kind == "CHANGE_SIGNATURE":
        entity = entities.get(args["entity"])
        satisfied = (bool(entity) and entity.get("stable_id") == args["entity_id"]
                     and entity.get("params") == args["params"] and entity.get("returns") == args["returns"])
        return (WitnessStatus.SATISFIED if satisfied else WitnessStatus.UNSATISFIED,
                "requested signature is present" if satisfied else "requested signature is absent")
    if kind == "SET_EFFECT":
        entity = entities.get(args["entity"])
        satisfied = bool(entity) and entity.get("stable_id") == args["entity_id"] and entity.get("effect") == args["effect"]
        return (WitnessStatus.SATISFIED if satisfied else WitnessStatus.UNSATISFIED,
                "requested effect is present" if satisfied else "requested effect is absent")
    # SET_METADATA is intentionally executable but not a program-intent witness.
    return WitnessStatus.INTENT_NOT_MACHINE_CHECKABLE, "metadata equality is not a supported program-intent witness"


def classify_recovery(
    *,
    base_revision: str,
    current_state: dict[str, Any],
    resulting_state: dict[str, Any],
    operation: dict[str, Any],
    legally_replayable: bool = True,
    infrastructure_error: str | None = None,
) -> RecoveryOutcome:
    current_revision = current_state.get("revision", "")
    resulting_revision = resulting_state.get("revision", "")
    changed = canonical_state_hash(current_state) != canonical_state_hash(resulting_state)
    if infrastructure_error:
        return RecoveryOutcome(RecoveryStatus.INFRA_ERROR, WitnessStatus.UNSATISFIED, changed,
                               base_revision, current_revision, resulting_revision, infrastructure_error)
    if current_revision != canonical_state_hash(current_state) or resulting_revision != canonical_state_hash(resulting_state):
        return RecoveryOutcome(RecoveryStatus.INFRA_ERROR, WitnessStatus.UNSATISFIED, changed,
                               base_revision, current_revision, resulting_revision, "state revision/hash mismatch")
    witness, reason = evaluate_intent(operation, resulting_state)
    if witness in {WitnessStatus.INVALID_OPERATION, WitnessStatus.INTENT_NOT_MACHINE_CHECKABLE}:
        return RecoveryOutcome(RecoveryStatus.RECOVERY_REJECTED, witness, changed,
                               base_revision, current_revision, resulting_revision, reason)
    if not legally_replayable:
        return RecoveryOutcome(RecoveryStatus.RECOVERY_REJECTED, witness, changed,
                               base_revision, current_revision, resulting_revision, "operation is not legal at current revision")
    if witness == WitnessStatus.SATISFIED:
        status = RecoveryStatus.RECOVERY_APPLIED if changed else RecoveryStatus.RECOVERY_ALREADY_SATISFIED
    else:
        status = RecoveryStatus.RECOVERY_UNRESOLVED
    return RecoveryOutcome(status, witness, changed, base_revision, current_revision, resulting_revision, reason)


def apply_operation(state: dict[str, Any], operation: dict[str, Any]) -> tuple[dict[str, Any], bool, str]:
    validation, reason = validate_operation(operation)
    if validation in {WitnessStatus.INVALID_OPERATION, WitnessStatus.INTENT_NOT_MACHINE_CHECKABLE}:
        return deepcopy(state), False, reason
    result = deepcopy(state)
    entities = result.setdefault("entities", {})
    args = operation["args"]
    kind = operation["kind"]
    if kind == "RENAME_ENTITY":
        old, new = args["old"], args["new"]
        if old not in entities:
            if new in entities:
                return deepcopy(state), True, "intent already satisfied"
            return deepcopy(state), False, "source entity is absent"
        if new in entities:
            return deepcopy(state), False, "destination entity already exists"
        entities[new] = entities.pop(old)
        for entity in entities.values():
            if isinstance(entity.get("calls"), list):
                entity["calls"] = [new if x == old else x for x in entity["calls"]]
    elif kind == "CHANGE_SIGNATURE":
        entity = entities.get(args["entity"])
        if entity is None:
            return deepcopy(state), False, "target entity is absent"
        entity["params"] = list(args["params"])
        entity["returns"] = args["returns"]
    elif kind == "SET_EFFECT":
        entity = entities.get(args["entity"])
        if entity is None:
            return deepcopy(state), False, "target entity is absent"
        entity["effect"] = args["effect"]
    elif kind == "SET_METADATA":
        result.setdefault("metadata", {})[args["path"]] = args["value"]
    return with_revision(result), True, "applied"


def bounded_reachability(
    current_state: dict[str, Any],
    intent_operation: dict[str, Any],
    available_actions: Iterable[dict[str, Any]],
    preserved_operations: Iterable[dict[str, Any]] = (),
    max_steps: int = 2,
) -> tuple[Reachability, str]:
    witness, reason = evaluate_intent(intent_operation, current_state)
    if witness == WitnessStatus.INTENT_NOT_MACHINE_CHECKABLE:
        return Reachability.UNKNOWN, reason
    if witness == WitnessStatus.INVALID_OPERATION:
        return Reachability.UNREACHABLE_UNDER_INTERFACE, reason
    if witness == WitnessStatus.SATISFIED:
        return Reachability.REACHABLE, "zero-step witness"
    actions = list(available_actions)
    for width in range(1, max_steps + 1):
        for sequence in product(actions, repeat=width):
            state = deepcopy(current_state)
            legal = True
            for action in sequence:
                state, legal, _ = apply_operation(state, action)
                if not legal:
                    break
            if not legal:
                continue
            goal, _ = evaluate_intent(intent_operation, state)
            preserved = all(evaluate_intent(op, state)[0] == WitnessStatus.SATISFIED for op in preserved_operations)
            if goal == WitnessStatus.SATISFIED and preserved:
                return Reachability.REACHABLE, f"witnessed by {width}-action public sequence"
    return Reachability.UNREACHABLE_UNDER_INTERFACE, f"no witness within public action bound {max_steps}"
