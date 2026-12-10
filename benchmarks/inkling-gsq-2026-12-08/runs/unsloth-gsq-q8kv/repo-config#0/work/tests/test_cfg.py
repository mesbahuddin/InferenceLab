import unittest
from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")


class TestCfgExtended(unittest.TestCase):
    def test_inline_comment_unquoted(self):
        d = parse("baud = 115200 ; default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_comment_char_without_space_kept(self):
        d = parse("baud = 115#200\n")
        self.assertEqual(d[""]["baud"], "115#200")

    def test_whole_line_comment(self):
        d = parse("; comment\n# comment\na = 1\n")
        self.assertEqual(d[""], {"a": "1"})

    def test_quoted_value_keeps_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_value_escapes(self):
        d = parse('name = "a\\"b \\\\ c"\n')
        self.assertEqual(d[""]["name"], 'a"b \\ c')

    def test_quoted_value_trailing_comment(self):
        d = parse('name = "val" ; trailing # comment\n')
        self.assertEqual(d[""]["name"], "val")

    def test_unterminated_quote_raises(self):
        with self.assertRaises(ValueError) as ctx:
            parse('name = "oops\n')
        self.assertIn("line 1", str(ctx.exception))

    def test_trailing_garbage_after_quote_raises(self):
        with self.assertRaises(ValueError) as ctx:
            parse('name = "val" junk\n')
        self.assertIn("line 1", str(ctx.exception))

    def test_line_continuation(self):
        d = parse("baud = 115\\\n200\nname = \"a\\\nb\"\n")
        self.assertEqual(d[""]["baud"], "115200")
        self.assertEqual(d[""]["name"], "ab")

    def test_invalid_line_raises_with_line_number(self):
        with self.assertRaises(ValueError) as ctx:
            parse("a = 1\n\nbad line\n")
        self.assertIn("line 3", str(ctx.exception))

    def test_continuation_counts_original_line(self):
        with self.assertRaises(ValueError) as ctx:
            parse("bad line\\\nfoo\n")
        self.assertIn("line 1", str(ctx.exception))

    def test_repeated_key_keeps_last(self):
        d = parse("a = 1\na = 2\n")
        self.assertEqual(d[""]["a"], "2")

    def test_section_values(self):
        d = parse("[uart]\nbaud = 9600 ; default\n")
        self.assertEqual(d["uart"]["baud"], "9600")


if __name__ == "__main__":
    unittest.main()
