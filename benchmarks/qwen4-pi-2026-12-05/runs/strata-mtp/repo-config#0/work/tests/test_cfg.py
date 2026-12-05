import unittest
from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")

    def test_inline_comment_semicolon(self):
        d = parse("[uart]\nbaud = 115200 ; default\n")
        self.assertEqual(d["uart"]["baud"], "115200")

    def test_inline_comment_hash(self):
        d = parse("name = uart # port\n")
        self.assertEqual(d[""]["name"], "uart")

    def test_inline_comment_needs_whitespace(self):
        d = parse("name = a;b#c\n")
        self.assertEqual(d[""]["name"], "a;b#c")

    def test_whole_line_comments(self):
        d = parse("; comment\n# also comment\na = 1\n")
        self.assertEqual(d, {"": {"a": "1"}})

    def test_quoted_value_with_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_value_then_comment(self):
        d = parse('name = "quoted" ; trailing comment\n')
        self.assertEqual(d[""]["name"], "quoted")

    def test_quoted_escapes(self):
        d = parse('name = "a \\" b \\\\ c"\n')
        self.assertEqual(d[""]["name"], 'a " b \\ c')

    def test_line_continuation(self):
        d = parse("msg = hello \\\n   world\n")
        self.assertEqual(d[""]["msg"], "hello world")

    def test_line_continuation_multiple(self):
        d = parse("[s]\nk = a\\\nb\\\nc\n")
        self.assertEqual(d["s"]["k"], "abc")

    def test_bad_line_raises(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\nthis is not valid\n")
        self.assertIn("line 2", str(cm.exception))

    def test_bad_line_first(self):
        with self.assertRaises(ValueError) as cm:
            parse("oops\n")
        self.assertIn("line 1", str(cm.exception))

    def test_repeated_key_last_wins(self):
        d = parse("a = 1\na = 2\n")
        self.assertEqual(d[""]["a"], "2")

    def test_keys_and_values_stripped(self):
        d = parse("  key  =   value  \n")
        self.assertEqual(d[""]["key"], "value")


if __name__ == "__main__":
    unittest.main()