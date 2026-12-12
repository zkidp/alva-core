import unittest
from text_sources import Replacement, TextSources


class TextSourcesTest(unittest.TestCase):
    def setUp(self):
        self.project = TextSources({"a.alva": b'a\r\nb\r\n', "other.alva": b'a\n'})

    def test_reads_and_search_include_core_and_surroundings(self):
        self.assertEqual(self.project.read_lines("a.alva", 1, 2).code, "a\r\nb\r\n")
        self.assertEqual(self.project.search("^a$").code, "a.alva:1: a\nother.alva:1: a")

    def test_rejections_leave_snapshot_intact(self):
        with self.assertRaises(ValueError):
            self.project.replace([Replacement("a.alva", "a", "z"),
                                  Replacement("other.alva", "a", "z")], {"a.alva"})
        self.assertEqual(self.project.files["a.alva"], "a\r\nb\r\n")

    def test_replace_preserves_bytes_outside_exact_match(self):
        result = self.project.replace([Replacement("a.alva", "a", "z")], {"a.alva"})
        self.assertEqual(result, {"a.alva": b'z\r\nb\r\n', "other.alva": b'a\n'})

    def test_regex_timeout_terminates_worker_and_allows_next_search(self):
        source = TextSources({"slow.alva": ("a" * 40 + "!").encode()})
        with self.assertRaises(TimeoutError):
            source.search("(a+)+$", wall_seconds=0.2)
        self.assertEqual(source.search("^a", wall_seconds=5).code,
                         "slow.alva:1: " + "a" * 40 + "!")
