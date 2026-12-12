#!/usr/bin/env python3
import json
import tempfile
import unittest
from pathlib import Path

from ss2_accounting_adapter import AccountingHold, normalize_usage
from ss2_execution_harness import HarnessHold, arm_contract, transactional_text_patch
from ss2_g1_components import G1Hold, generate_repair_closure, normalized_atom_multiset, parse_plain, parse_structured, serialize_plain, serialize_structured


DIAGNOSTIC = {
    "diagnostic_code": "TEST-001", "cause": "type mismatch", "affected_entity": "m.f",
    "location": {"module": "m", "span": "1:1-1:4"},
    "facts": [{"kind": "type", "subject": "f", "value": "Int"}],
}


class G1Tests(unittest.TestCase):
    def test_plain_structured_round_trip_atoms(self):
        self.assertEqual(normalized_atom_multiset(parse_plain(serialize_plain(DIAGNOSTIC))), normalized_atom_multiset(parse_structured(serialize_structured(DIAGNOSTIC))))

    def test_generator_denies_unknown_and_oracles(self):
        base = {"program_state": {}, "compiler_graphs": {"edges": []}, "diagnostic": DIAGNOSTIC, "public_config": {}}
        for key in ("task_correctness_oracle", "mechanical_impact_oracle", "gold", "verifier", "schedule_seed", "unknown"):
            with self.assertRaises(G1Hold): generate_repair_closure(base | {key: {}}, [])

    def test_generator_does_not_mutate_inputs(self):
        base = {"program_state": {}, "compiler_graphs": {"edges": []}, "diagnostic": DIAGNOSTIC, "public_config": {}}
        before = json.dumps(base, sort_keys=True)
        generate_repair_closure(base, [])
        self.assertEqual(json.dumps(base, sort_keys=True), before)

    def test_arm_contract_invariant(self):
        contracts = [arm_contract(arm) for arm in ("P", "S", "R")]
        for key in ("mutation_capabilities", "automatic_mutation", "transaction_lifecycle", "check_path", "verifier_path", "termination_rule"):
            self.assertEqual(len({json.dumps(c[key], sort_keys=True) for c in contracts}), 1)

    def test_automatic_mutation_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "a.txt"; path.write_text("old", encoding="utf-8")
            with self.assertRaises(HarnessHold): transactional_text_patch(Path(temp), "a.txt", "old", "new", agent_invoked=False, check=lambda _: True)
            self.assertEqual(path.read_text(encoding="utf-8"), "old")

    def test_transaction_abort_and_commit(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "a.txt"; path.write_text("old", encoding="utf-8")
            self.assertEqual(transactional_text_patch(Path(temp), "a.txt", "old", "bad", agent_invoked=True, check=lambda _: False)["status"], "ABORTED")
            self.assertEqual(path.read_text(encoding="utf-8"), "old")
            self.assertEqual(transactional_text_patch(Path(temp), "a.txt", "old", "new", agent_invoked=True, check=lambda _: True)["status"], "COMMITTED")
            self.assertEqual(path.read_text(encoding="utf-8"), "new")

    def test_accounting_pass_and_fail_closed(self):
        good = normalize_usage({"input_tokens": 10, "output_tokens": 5, "total_tokens": 15, "input_tokens_details": {"cached_tokens": 4}, "output_tokens_details": {"reasoning_tokens": 2}})
        self.assertEqual(good["provider_total_tokens"], 15)
        for raw in ({}, {"input_tokens": 1, "output_tokens": 1, "total_tokens": 3}, {"input_tokens": 1, "output_tokens": 1, "total_tokens": 2, "output_tokens_details": {"reasoning_tokens": 2}}):
            with self.assertRaises(AccountingHold): normalize_usage(raw)


if __name__ == "__main__": unittest.main()
