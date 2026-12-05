import unittest
from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")


class TestCfgExtended(unittest.TestCase):
    def test_inline_comment_after_whitespace(self):
        d = parse("baud = 115200 ; default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_hash_comment_after_whitespace(self):
        d = parse("baud = 115200 # default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_comment_char_without_preceding_space_kept(self):
        d = parse("a = b#c\n")
        self.assertEqual(d[""]["a"], "b#c")

    def test_whole_line_comments(self):
        d = parse("# comment\n; comment\n\n[uart]\n")
        self.assertEqual(d, {"": {}, "uart": {}})

    def test_quoted_value_keeps_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_value_with_comment_after_quote(self):
        d = parse('name = "x" ; trailing\n')
        self.assertEqual(d[""]["name"], "x")

    def test_quoted_escapes(self):
        d = parse('name = "a \\"b \\\\ c"\n')
        self.assertEqual(d[""]["name"], 'a "b \\ c')

    def test_line_continuation(self):
        d = parse("a = foo\\\n   bar\n")
        self.assertEqual(d[""]["a"], "foobar")

    def test_line_continuation_then_error_line_number(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = b\\\n  c\nbad line\n")
        self.assertIn("line 3", str(cm.exception))

    def test_repeated_key_last_wins(self):
        d = parse("a = 1\na = 2\n")
        self.assertEqual(d[""]["a"], "2")

    def test_invalid_line_raises_with_line_number(self):
        with self.assertRaises(ValueError) as cm:
            parse("ok = 1\nnot a valid line\n")
        self.assertIn("line 2", str(cm.exception))

    def test_unterminated_quote_raises(self):
        with self.assertRaises(ValueError) as cm:
            parse('a = "oops\n')
        self.assertIn("line 1", str(cm.exception))

    def test_content_after_closing_quote_raises(self):
        with self.assertRaises(ValueError) as cm:
            parse('a = "x" junk\n')
        self.assertIn("line 1", str(cm.exception))

    def test_key_and_value_stripped(self):
        d = parse("  key  =  value  \n")
        self.assertEqual(d[""]["key"], "value")


if __name__ == "__main__":
    unittest.main()
