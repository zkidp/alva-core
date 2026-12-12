import unittest

from prototype.recovery_contract import (
    Reachability,
    RecoveryStatus,
    WitnessStatus,
    apply_operation,
    bounded_reachability,
    classify_recovery,
    with_revision,
)


def state(entities, metadata=None):
    return with_revision({"entities": entities, "metadata": metadata or {}})


RENAME = {"kind": "RENAME_ENTITY", "args": {"old": "calculate_price", "new": "compute_price", "entity_id": "fn.price"}}
SIGNATURE = {"kind": "CHANGE_SIGNATURE", "args": {"entity": "price", "entity_id": "fn.price", "params": ["x", "mode"], "returns": "int"}}


class RecoveryContractTests(unittest.TestCase):
    def test_false_success_no_change_intent_absent_is_unresolved(self):
        before = state({"calculate_price": {"stable_id": "fn.price", "params": ["x"], "returns": "int", "calls": []}})
        out = classify_recovery(base_revision="old", current_state=before, resulting_state=before, operation=RENAME)
        self.assertEqual(out.status, RecoveryStatus.RECOVERY_UNRESOLVED)
        self.assertFalse(out.state_changed)

    def test_no_change_because_other_writer_satisfied_is_already_satisfied(self):
        before = state({"compute_price": {"stable_id": "fn.price", "params": ["x"], "returns": "int", "calls": []}})
        out = classify_recovery(base_revision="old", current_state=before, resulting_state=before, operation=RENAME)
        self.assertEqual(out.status, RecoveryStatus.RECOVERY_ALREADY_SATISFIED)

    def test_state_change_without_intent_is_unresolved(self):
        before = state({"calculate_price": {"stable_id": "fn.price", "params": ["x"], "returns": "int", "calls": []}})
        after = state({"calculate_price": {"stable_id": "fn.price", "params": ["x"], "returns": "int", "calls": []}}, {"note": "changed"})
        out = classify_recovery(base_revision="old", current_state=before, resulting_state=after, operation=RENAME)
        self.assertEqual(out.status, RecoveryStatus.RECOVERY_UNRESOLVED)
        self.assertTrue(out.state_changed)

    def test_state_change_and_intent_is_applied(self):
        before = state({"calculate_price": {"stable_id": "fn.price", "params": ["x"], "returns": "int", "calls": []}})
        after, legal, _ = apply_operation(before, RENAME)
        self.assertTrue(legal)
        out = classify_recovery(base_revision="old", current_state=before, resulting_state=after, operation=RENAME)
        self.assertEqual(out.status, RecoveryStatus.RECOVERY_APPLIED)

    def test_same_destination_name_with_wrong_identity_is_unresolved(self):
        before = state({"calculate_price": {"stable_id": "fn.price"}})
        after = state({"compute_price": {"stable_id": "fn.unrelated"}})
        out = classify_recovery(base_revision="old", current_state=before, resulting_state=after, operation=RENAME)
        self.assertEqual(out.status, RecoveryStatus.RECOVERY_UNRESOLVED)

    def test_stale_signature_change_applies(self):
        before = state({"price": {"stable_id": "fn.price", "params": ["x"], "returns": "int", "effect": "pure"},
                        "audit": {"stable_id": "fn.audit", "params": [], "returns": "unit", "effect": "io"}})
        after, legal, _ = apply_operation(before, SIGNATURE)
        self.assertTrue(legal)
        out = classify_recovery(base_revision="stale", current_state=before, resulting_state=after, operation=SIGNATURE)
        self.assertEqual(out.status, RecoveryStatus.RECOVERY_APPLIED)
        self.assertIn("audit", after["entities"])

    def test_commuting_edit_preserves_concurrent_fact(self):
        before = state({"price": {"stable_id": "fn.price", "params": ["x"], "returns": "int", "effect": "pure"},
                        "audit": {"stable_id": "fn.audit", "params": [], "returns": "unit", "effect": "io"}})
        op = {"kind": "SET_EFFECT", "args": {"entity": "price", "entity_id": "fn.price", "effect": "io"}}
        after, legal, _ = apply_operation(before, op)
        self.assertTrue(legal)
        self.assertEqual(after["entities"]["audit"]["effect"], "io")

    def test_genuine_rename_conflict_is_rejected(self):
        before = state({"calculate_price": {"stable_id": "fn.price"}, "compute_price": {"stable_id": "fn.other"}})
        after, legal, _ = apply_operation(before, RENAME)
        self.assertFalse(legal)
        out = classify_recovery(base_revision="old", current_state=before, resulting_state=after,
                                operation=RENAME, legally_replayable=False)
        self.assertEqual(out.status, RecoveryStatus.RECOVERY_REJECTED)

    def test_invalid_operation_is_rejected(self):
        before = state({})
        invalid = {"kind": "RENAME_ENTITY", "args": {"old": "x", "entity_id": "fn.x"}}
        out = classify_recovery(base_revision="old", current_state=before, resulting_state=before, operation=invalid)
        self.assertEqual(out.status, RecoveryStatus.RECOVERY_REJECTED)
        self.assertEqual(out.witness_status, WitnessStatus.INVALID_OPERATION)

    def test_unsupported_witness_is_explicit(self):
        before = state({})
        unsupported = {"kind": "REWRITE_BEHAVIOR", "args": {"request": "make it faster"}}
        out = classify_recovery(base_revision="old", current_state=before, resulting_state=before, operation=unsupported)
        self.assertEqual(out.status, RecoveryStatus.RECOVERY_REJECTED)
        self.assertEqual(out.witness_status, WitnessStatus.INTENT_NOT_MACHINE_CHECKABLE)

    def test_revision_mismatch_is_infra_error(self):
        before = state({})
        broken = dict(before)
        broken["revision"] = "wrong"
        out = classify_recovery(base_revision="old", current_state=broken, resulting_state=before, operation=RENAME)
        self.assertEqual(out.status, RecoveryStatus.INFRA_ERROR)

    def test_reachable_while_preserving_concurrent_fact(self):
        before = state({"calculate_price": {"stable_id": "fn.price"}, "audit": {"stable_id": "fn.audit", "effect": "io"}})
        preserve = {"kind": "SET_EFFECT", "args": {"entity": "audit", "entity_id": "fn.audit", "effect": "io"}}
        result, _ = bounded_reachability(before, RENAME, [RENAME], [preserve], max_steps=1)
        self.assertEqual(result, Reachability.REACHABLE)

    def test_unreachable_under_bounded_interface(self):
        before = state({"calculate_price": {"stable_id": "fn.price"}})
        unrelated = {"kind": "SET_METADATA", "args": {"path": "note", "value": "x"}}
        result, _ = bounded_reachability(before, RENAME, [unrelated], max_steps=2)
        self.assertEqual(result, Reachability.UNREACHABLE_UNDER_INTERFACE)

    def test_unknown_for_non_machine_checkable_intent(self):
        before = state({})
        unsupported = {"kind": "REWRITE_BEHAVIOR", "args": {"request": "preserve intent"}}
        result, _ = bounded_reachability(before, unsupported, [], max_steps=2)
        self.assertEqual(result, Reachability.UNKNOWN)


if __name__ == "__main__":
    unittest.main()
