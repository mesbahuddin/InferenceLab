import unittest
from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")


class TestCfgExtended(unittest.TestCase):
    def test_inline_comment(self):
        d = parse("baud = 115200 ; default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_hash_comment(self):
        d = parse("baud = 115200 # default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_whole_line_comments(self):
        d = parse("; comment\n# comment\na = 1\n")
        self.assertEqual(d[""]["a"], "1")

    def test_quoted_value(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_escapes(self):
        d = parse('k = "a \\" b \\\\ c"\n')
        self.assertEqual(d[""]["k"], 'a " b \\ c')

    def test_comment_after_closing_quote(self):
        d = parse('name = "a" ; trailing\n')
        self.assertEqual(d[""]["name"], "a")

    def test_continuation(self):
        d = parse("k = one \\\n   two\n")
        self.assertEqual(d[""]["k"], "one two")

    def test_continuation_with_comment(self):
        d = parse("a = 1 \\\n   ; comment\n")
        self.assertEqual(d[""]["a"], "1")

    def test_continuation_quoted(self):
        d = parse('name = "foo \\\nbar"\n')
        self.assertEqual(d[""]["name"], "foo bar")

    def test_error_line_number(self):
        with self.assertRaises(ValueError) as ctx:
            parse("good = 1\nbad line\n")
        self.assertIn("line 2", str(ctx.exception))

    def test_error_line_number_after_continuation(self):
        with self.assertRaises(ValueError) as ctx:
            parse("k = one \\\nsecond\nthird\n")
        self.assertIn("line 3", str(ctx.exception))

    def test_unterminated_quote(self):
        with self.assertRaises(ValueError) as ctx:
            parse('name = "oops\n')
        self.assertIn("line 1", str(ctx.exception))

    def test_junk_after_closing_quote(self):
        with self.assertRaises(ValueError) as ctx:
            parse('name = "a" junk\n')
        self.assertIn("line 1", str(ctx.exception))

    def test_repeated_key_last_wins(self):
        d = parse("a = 1\na = 2\n")
        self.assertEqual(d[""]["a"], "2")

    def test_unquoted_semicolon_not_after_ws(self):
        d = parse("k = v;comment\n")
        self.assertEqual(d[""]["k"], "v;comment")


if __name__ == "__main__":
    unittest.main()
