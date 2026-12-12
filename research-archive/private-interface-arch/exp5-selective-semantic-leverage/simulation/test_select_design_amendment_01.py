"""Synthetic fixtures for the P0-13 Amendment-01 selector.

Uses constructed OC result rows only; never uses a real amendment extension
outcome (none exists yet).
"""

from __future__ import annotations

import unittest

import select_design as sd
import select_design_amendment_01 as am
from test_select_design import (
    _all_pass_neutral,
    _all_pass_power,
    _make_config,
    _metric,
    _size_record,
    _with_canonical_100k,
)


def _fail_applicable_for_n(rows: list[dict], n_total: int) -> None:
    for row in rows:
        parsed = sd.parse_scenario_id(row["scenario_id"])
        if parsed.kind != "applicable" or parsed.total_n != n_total:
            continue
        if "set-only" not in row["scenario_id"]:
            row["metrics"]["p_detection"] = _metric(0.40)
            row["metrics"]["p_h1_pass"] = _metric(0.40)


def _grid01_evidence():
    """Grid-01 style: all old Ns fail (matches real HOLD)."""
    rows = []
    for per_family in (10, 12, 15, 18, 20, 24):
        rows += _all_pass_power(per_family)
    for row in rows:
        if "set-only" not in row["scenario_id"]:
            row["metrics"]["p_detection"] = _metric(0.40)
            row["metrics"]["p_h1_pass"] = _metric(0.40)
    for n in (18, 24, 30, 36):
        neutral_rows = _all_pass_neutral(n)
        _fail_neutral_for_n(neutral_rows)
        rows += neutral_rows
    config = _make_config(rows)
    return rows, config


def _extension_evidence(passing_n_total: int, passing_neutral_n: int, *, second_pass_n: int | None = None):
    """Extension style: new Ns, one applicable + one neutral passing."""
    rows = []
    for per_family in (27, 30, 33, 36, 40, 45, 50):
        rows += _all_pass_power(per_family)
    for row in rows:
        if "set-only" not in row["scenario_id"]:
            row["metrics"]["p_detection"] = _metric(0.40)
            row["metrics"]["p_h1_pass"] = _metric(0.40)
    _restore_power_for_n(rows, passing_n_total)
    if second_pass_n is not None:
        _restore_power_for_n(rows, second_pass_n)
    for n in am.AM01_NEUTRAL_TOTALS:
        neutral_rows = _all_pass_neutral(n)
        if n == passing_neutral_n:
            _fail_neutral_for_n(neutral_rows, keep_passing=True)
        else:
            _fail_neutral_for_n(neutral_rows)
        rows += neutral_rows
    config = _make_config(rows)
    return rows, config


def _fail_neutral_for_n(rows: list[dict], keep_passing: bool = False) -> None:
    for row in rows:
        if row["scenario_id"].endswith("-dm005"):
            row["metrics"]["p_neutral_safety_pass"] = _metric(
                0.95 if keep_passing else 0.30
            )
            row["metrics"]["p_neutral_safety_fail"] = _metric(
                0.05 if keep_passing else 0.70
            )


def _restore_power_for_n(rows: list[dict], n_total: int) -> None:
    for row in rows:
        parsed = sd.parse_scenario_id(row["scenario_id"])
        if parsed.kind != "applicable" or parsed.total_n != n_total:
            continue
        if "set-only" not in row["scenario_id"]:
            row["metrics"]["p_detection"] = _metric(0.95)
            row["metrics"]["p_h1_pass"] = _metric(0.95)


class AmendedUnionTests(unittest.TestCase):
    def test_union_ascending_and_unique(self):
        self.assertEqual(
            am.APPLICABLE_UNION,
            (30, 36, 45, 54, 60, 72, 81, 90, 99, 108, 120, 135, 150),
        )
        self.assertEqual(
            am.NEUTRAL_UNION,
            (18, 24, 30, 36, 42, 48, 54, 60, 66, 72),
        )
        self.assertEqual(len(am.APPLICABLE_UNION), len(set(am.APPLICABLE_UNION)))
        self.assertEqual(len(am.NEUTRAL_UNION), len(set(am.NEUTRAL_UNION)))


class AmendedSearchTests(unittest.TestCase):
    def test_grid01_hold_retained_extension_picks_smallest_pass(self):
        g_rows, g_config = _grid01_evidence()
        e_rows, e_config = _extension_evidence(passing_n_total=81, passing_neutral_n=42)
        decision = am.search(g_rows, g_config, e_rows, e_config, _size_record())
        self.assertEqual(decision["applicable"]["provisional_n"], 81)
        self.assertEqual(decision["applicable"]["immediately_smaller_n"], 72)
        self.assertEqual(decision["neutral"]["provisional_n"], 42)
        self.assertEqual(decision["neutral"]["immediately_smaller_n"], 36)
        conf = decision["confirmation_configs"]
        self.assertEqual(
            {sd.parse_scenario_id(s["scenario_id"]).total_n for s in conf["applicable"]["scenarios"]},
            {81, 72},
        )
        self.assertEqual(
            {sd.parse_scenario_id(s["scenario_id"]).total_n for s in conf["neutral"]["scenarios"]},
            {42, 36},
        )
        self.assertTrue(all(s["studies"] == 100_000 for s in conf["applicable"]["scenarios"]))

    def test_all_extensions_fail_holds(self):
        g_rows, g_config = _grid01_evidence()
        e_rows = []
        for per_family in (27, 30, 33, 36, 40, 45, 50):
            e_rows += _all_pass_power(per_family)
        for row in e_rows:
            if "set-only" not in row["scenario_id"]:
                row["metrics"]["p_detection"] = _metric(0.30)
                row["metrics"]["p_h1_pass"] = _metric(0.30)
        for n in am.AM01_NEUTRAL_TOTALS:
            neutral_rows = _all_pass_neutral(n)
            _fail_neutral_for_n(neutral_rows)
            e_rows += neutral_rows
        e_config = _make_config(e_rows)
        decision = am.search(g_rows, g_config, e_rows, e_config, _size_record())
        self.assertTrue(decision["applicable"]["hold"])
        self.assertTrue(decision["neutral"]["hold"])

    def test_extension_config_mismatch_holds(self):
        g_rows, g_config = _grid01_evidence()
        e_rows, e_config = _extension_evidence(81, 42)
        e_rows.pop(0)
        with self.assertRaises(sd.SelectorError) as ctx:
            am.search(g_rows, g_config, e_rows, e_config, _size_record())
        self.assertIn("HOLD_E5_SCENARIO_SET_MISMATCH", str(ctx.exception))

    def test_merged_evidence_deterministic(self):
        g_rows, g_config = _grid01_evidence()
        e_rows, e_config = _extension_evidence(81, 42)
        a = am.search(g_rows, g_config, e_rows, e_config, _size_record())
        b = am.search(g_rows, g_config, e_rows, e_config, _size_record())
        self.assertEqual(a, b)


class AmendedConfirmTests(unittest.TestCase):
    def test_smaller_passes_selects_smaller(self):
        g_rows, g_config = _grid01_evidence()
        e_rows, e_config = _extension_evidence(81, 42)
        search_dec = am.search(g_rows, g_config, e_rows, e_config, _size_record())
        rows100 = _with_canonical_100k(
            _all_pass_power(24) + _all_pass_power(27)
            + _all_pass_neutral(36) + _all_pass_neutral(42)
        )
        outcome = am.confirm(
            g_rows, g_config, e_rows, e_config, rows100, _size_record(), search_dec
        )
        self.assertEqual(outcome["applicable"]["decision"], "SELECT_SMALLER")
        self.assertEqual(outcome["applicable"]["selected_n"], 72)
        self.assertEqual(outcome["neutral"]["decision"], "SELECT_SMALLER")
        self.assertEqual(outcome["neutral"]["selected_n"], 36)

    def test_search_decision_binding_enforced(self):
        g_rows, g_config = _grid01_evidence()
        e_rows, e_config = _extension_evidence(81, 42)
        search_dec = am.search(g_rows, g_config, e_rows, e_config, _size_record())
        import copy
        tampered = copy.deepcopy(search_dec)
        tampered["applicable"]["provisional_n"] = 90
        rows100 = _with_canonical_100k(
            _all_pass_power(24) + _all_pass_power(27)
            + _all_pass_neutral(36) + _all_pass_neutral(42)
        )
        with self.assertRaises(sd.SelectorError) as ctx:
            am.confirm(
                g_rows, g_config, e_rows, e_config, rows100, _size_record(), tampered
            )
        self.assertIn("HOLD_E5_SEARCH_DECISION_BINDING_MISMATCH", str(ctx.exception))

    def test_previous_confirm_state_chain_verified(self):
        """P0-20: a prior NEEDS_NEXT state bound to different evidence must HOLD."""
        g_rows, g_config = _grid01_evidence()
        e_rows, e_config = _extension_evidence(81, 42, second_pass_n=90)
        search_dec = am.search(g_rows, g_config, e_rows, e_config, _size_record())
        self.assertEqual(
            [c["n"] for c in search_dec["applicable"]["candidates"] if c["pass"]],
            [81, 90],
        )
        import hashlib, json as _json

        def sha(payload) -> str:
            return hashlib.sha256(
                _json.dumps(payload, sort_keys=True).encode("utf-8")
            ).hexdigest()

        # Round 1: 100k makes both provisional and smaller FAIL -> NEEDS_NEXT
        rows100_r1 = _with_canonical_100k(
            _all_pass_power(24) + _all_pass_power(27)
            + _all_pass_neutral(36) + _all_pass_neutral(42)
        )
        for row in rows100_r1:
            if row["scenario_id"].startswith(("power-n24-", "power-n27-")):
                if "set-only" not in row["scenario_id"]:
                    row["metrics"]["p_detection"] = _metric(0.30)
                    row["metrics"]["p_h1_pass"] = _metric(0.30)
        _fail_neutral_for_n([r for r in rows100_r1 if r["scenario_id"].startswith("neutral-n36-")])
        _fail_neutral_for_n([r for r in rows100_r1 if r["scenario_id"].startswith("neutral-n42-")])
        r1 = am.confirm(
            g_rows, g_config, e_rows, e_config, rows100_r1, _size_record(), search_dec
        )
        self.assertEqual(r1["applicable"]["decision"], "NEEDS_NEXT_CONFIRMATION")
        # Attach the evidence-chain SHAs as the CLI main() would.
        r1 = dict(r1)
        r1["grid01_results_sha256"] = sha(g_rows)
        r1["extension_results_sha256"] = sha(e_rows)
        r1["grid01_config_sha256"] = sha(g_config)
        r1["extension_config_sha256"] = sha(e_config)
        r1["search_decision_sha256"] = sha(search_dec)
        r1["size_record_sha256"] = sha(_size_record())
        r1["selector_am01_sha256"] = "sel-am01"
        r1["base_selector_sha256"] = "base-sel"

        # Round 2: swap in a different extension evidence set (tampered chain)
        e_rows2, e_config2 = _extension_evidence(90, 48, second_pass_n=99)
        rows100_r2 = _with_canonical_100k(
            _all_pass_power(27) + _all_pass_power(30)
            + _all_pass_neutral(42) + _all_pass_neutral(48)
        )
        with self.assertRaises(sd.SelectorError) as ctx:
            am.confirm(
                g_rows, g_config, e_rows2, e_config2, rows100_r2,
                _size_record(), search_dec, previous_confirm=r1,
                previous_confirm_shas={
                    "grid01_results_sha256": sha(g_rows),
                    "extension_results_sha256": sha(e_rows2),
                    "grid01_config_sha256": sha(g_config),
                    "extension_config_sha256": sha(e_config2),
                    "search_decision_sha256": sha(search_dec),
                    "size_record_sha256": sha(_size_record()),
                    "selector_am01_sha256": "sel-am01",
                    "base_selector_sha256": "base-sel",
                },
            )
        self.assertIn("HOLD_E5_CONFIRM_STATE_BINDING_MISMATCH", str(ctx.exception))


if __name__ == "__main__":
    unittest.main()
