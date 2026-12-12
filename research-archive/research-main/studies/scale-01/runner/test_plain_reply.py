import unittest
from plain_reply import REPLY_BYTES, code_page, provider_message


class PlainReplyTest(unittest.TestCase):
    def test_same_code_preserves_quotes_and_newlines(self):
        code = 'fn f() -> string { "quoted" }\n// second line\n'
        for arm in ("T0", "T1", "N"):
            message = provider_message(arm, code_page("m.f", code))
            self.assertEqual(message["content"].split("\n", 1)[1], code)

    def test_pages_reconstruct_unicode_without_exceeding_bound(self):
        code = '"字🙂\n' * 5000
        parts = []
        offset = 0
        while offset is not None:
            page = code_page("m.f", code, offset)
            self.assertLessEqual(len(page.text.encode()), REPLY_BYTES)
            parts.append(page.code)
            offset = page.next_offset
        self.assertEqual("".join(parts), code)

    def test_rejects_invalid_offset_and_header(self):
        for identifier, offset in (("a\nb", 0), ("a", 1), ("a", -1), ("a", 100)):
            with self.assertRaises(ValueError):
                code_page(identifier, "字", offset)


if __name__ == "__main__":
    unittest.main()
