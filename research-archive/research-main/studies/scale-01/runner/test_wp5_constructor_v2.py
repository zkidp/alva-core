import json
import unittest

from wp5_constructor_v2 import CellStop, Navigator, TOKEN_LIMIT


class AmendmentTests(unittest.TestCase):
    def test_crossing_retains_full_reply_and_blocks_publication(self):
        replies = iter(["ab", "éx"])
        dispatched = []

        def call(name, arguments):
            dispatched.append(name)
            return next(replies)

        nav = Navigator(call, "N", len, TOKEN_LIMIT - 2)
        self.assertEqual(nav.call("revision", {}), "ab")
        self.assertEqual(nav.tokens, TOKEN_LIMIT)
        with self.assertRaises(CellStop) as crossing:
            nav.call("prepare_change", {})
        self.assertEqual(crossing.exception.status, "EXCEEDED")
        self.assertEqual(nav.tokens, TOKEN_LIMIT + 3)
        self.assertEqual(nav.calls[-1]["reply"], "éx")
        with self.assertRaises(CellStop):
            nav.call("publish_change", {})
        self.assertEqual(dispatched, ["revision", "prepare_change"])

    def test_outer_offsets_are_utf8_and_can_pass_four_pages(self):
        def call(name, args):
            offset = args.get("offset", 0)
            suffix = f" next={offset + 2}" if offset < 10 else ""
            return f"code r1 search offset={offset}{suffix}\né"

        nav = Navigator(call, "T0", len, 0)
        self.assertEqual(nav.pages("search", {}), "é" * 6)
        self.assertEqual(len(nav.calls), 6)

    def test_outer_offset_without_progress_ends_the_cell(self):
        nav = Navigator(lambda *_: "code r1 search offset=0 next=0\n", "T0", len, 0)
        with self.assertRaisesRegex(CellStop, "BYTE_PAGINATION_NO_PROGRESS"):
            nav.pages("search", {})
        self.assertEqual(len(nav.calls), 1)

    def test_native_offset_without_progress_ends_the_cell(self):
        def call(name, args):
            return json.dumps({"matches": [{"function": "module.f"}], "next_offset": 20})

        nav = Navigator(call, "N", len, 0)
        with self.assertRaisesRegex(CellStop, "NATIVE_PAGINATION_NO_PROGRESS"):
            nav.pages("search_functions", {"query": "foo"}, native=True)
        self.assertEqual(len(nav.calls), 2)

    def test_candidate_order_and_dedup_without_old_cap(self):
        nav = Navigator(lambda *_: "code r1 f offset=0\nfn f() -> i64 pure { 1 }", "N", len, 0)
        identities = [f"module.f{index}" for index in range(15)]
        nav.read_candidates([("function", name, None) for name in identities * 2])
        self.assertEqual(nav.entities, identities)
        self.assertEqual(len(nav.calls), 15)
