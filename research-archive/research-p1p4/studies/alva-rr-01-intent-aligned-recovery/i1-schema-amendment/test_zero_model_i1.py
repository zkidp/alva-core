"""Zero-model regression for the I1 schema adapter and unchanged host path."""

from __future__ import annotations

import json
from pathlib import Path
import tempfile
import unittest

import runtime_i1 as i1


class I1Tests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.population = json.loads((i1.RR005 / "REACHABILITY-QUALIFICATION.json").read_text(encoding="utf-8"))["population"]
        cls.tools = i1.tool_definitions()
        cls.schemas = {tool["name"]: tool["parameters"] for tool in cls.tools}

    def test_all_frozen_operations_validate(self) -> None:
        schema = self.schemas["recover_operation"]
        for task in self.population:
            value = {"base_revision": task["base_state"]["revision"], "operation": task["authorized_operation"]}
            self.assertTrue(i1.schema_accepts(schema, value), task["task_id"])
            self.assertIsNone(i1.validate_args(schema, value)[1])

    def test_closed_domain_rejects_invalid_operations(self) -> None:
        schema = self.schemas["recover_operation"]
        bad = {"base_revision": "r", "operation": {"kind": "DELETE_ENTITY", "args": {}}}
        self.assertFalse(i1.schema_accepts(schema, bad))
        self.assertEqual(i1.validate_args(schema, bad)[1]["code"], "INVALID_ARGUMENT_VALUE")

    def test_actual_host_transition_unchanged_across_arms(self) -> None:
        task = self.population[0]
        with tempfile.TemporaryDirectory(prefix="rr01-i1-test-") as temp:
            root = Path(temp)
            hosts = [i1.Host(task, arm, root / arm / "workspace", root / arm / "evidence") for arm in ("A0", "A1")]
            values = []
            for host in hosts:
                value, stop = host.dispatch("recover_operation", {"base_revision": task["base_state"]["revision"], "operation": task["authorized_operation"]})
                self.assertIsNone(stop)
                values.append((host.source, host.revision, host.internal_witness_events[-1], value))
            self.assertEqual(values[0][0], values[1][0])
            self.assertEqual(values[0][1], values[1][1])
            self.assertEqual(values[0][2], values[1][2])
            self.assertNotEqual(values[0][3]["result"], values[1][3]["result"])


if __name__ == "__main__":
    unittest.main()
