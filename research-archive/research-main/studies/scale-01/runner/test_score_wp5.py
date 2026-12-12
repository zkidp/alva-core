"""Synthetic counts exercise the registered WP5 branches without task inputs."""
import unittest

from score_wp5 import ARMS, SIZES, score


DRAW = {category: {"formal": [f"{category}{i}" for i in range(4)]} for category in ("L", "X", "D")}


def rows():
    for category, entry in DRAW.items():
        for task in entry["formal"]:
            for arm in ARMS:
                for index, size in enumerate(SIZES):
                    growth = 0 if category == "L" else {"N": 1, "T1": 2, "T0": 3}[arm] * index
                    yield {"task": task, "arm": arm, "size": size, "status": "PASS",
                           "context_tokens": 1000 + growth}


class ScoreTests(unittest.TestCase):
    def test_tiny_strict_paired_difference_continues(self):
        outcome = score(list(rows()), DRAW)
        self.assertEqual(outcome["status"], "CONTINUE_WP6")
        self.assertEqual(outcome["accepted_cells"], 144)
        self.assertTrue(all(value < 0 for value in outcome["paired_medians"].values()))

    def test_proportional_t1_tie_uses_o1_c1(self):
        cells = list(rows())
        for row in cells:
            if row["task"].startswith("D") and row["arm"] == "N":
                row["context_tokens"] = 2 * (2 * row["context_tokens"] - 1000)
        outcome = score(cells, DRAW)
        self.assertEqual(outcome["paired_medians"]["D"], 0)
        self.assertEqual(outcome["status"], "CONTINUE_WP6")
        self.assertEqual(outcome["conclusion_ceiling"], "C1")

    def test_t0_tie_stops(self):
        cells = list(rows())
        for row in cells:
            if row["task"].startswith(("X", "D")):
                row["context_tokens"] = 1000 + (0 if row["arm"] == "T1" else 3) * list(SIZES).index(row["size"])
        outcome = score(cells, DRAW)
        self.assertTrue(outcome["status"].startswith("STOP_"))
        self.assertIsNone(outcome["conclusion_ceiling"])

    def test_c2_precedes_c1(self):
        self.assertEqual(score(list(rows()), DRAW)["conclusion_ceiling"], "C2")

    def test_invalid_and_duplicate_counts(self):
        with self.assertRaises(ValueError):
            score(list(rows()) + [next(rows())], DRAW)
        cells = list(rows())
        cells[0]["context_tokens"] = None
        with self.assertRaises(ValueError):
            score(cells, DRAW)

    def test_synthetic_shape_requires_explicit_mode(self):
        draw = {k: {"formal": v["formal"][:2]} for k,v in DRAW.items()}
        cells = [r for r in rows() if r["task"] in sum([v["formal"] for v in draw.values()], [])]
        with self.assertRaises(ValueError):
            score(cells, draw)
        result = score(cells, draw, synthetic=True)
        self.assertEqual(result["expected_cells"], 72)
        self.assertTrue(result["synthetic_only"])

    def test_l_threshold_equality_and_missing_cell(self):
        cells = list(rows())
        row = next(r for r in cells if r["task"] == "L0" and r["size"] == "S4")
        row["context_tokens"] = 1050
        self.assertEqual(score(cells[:-1], DRAW)["status"], "INCOMPLETE_NO_DECISION")
        row["context_tokens"] = 1051
        self.assertEqual(score(cells[:-1], DRAW)["status"], "RETURN_WP1_WP3_L_SCALE_EFFECT")
