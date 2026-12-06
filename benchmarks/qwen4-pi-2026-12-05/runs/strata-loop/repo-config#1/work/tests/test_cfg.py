import unittest
from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")

    def test_inline_comment_semicolon(self):
        d = parse("baud = 115200 ; default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_inline_comment_hash(self):
        d = parse("baud = 9600 # fast\n")
        self.assertEqual(d[""]["baud"], "9600")

    def test_comment_not_split_without_leading_space(self):
        d = parse("name = a;b#c\n")
        self.assertEqual(d[""]["name"], "a;b#c")

    def test_whole_line_comments(self):
        d = parse("; header\n# note\n[sec]\n; inside\nx = 1\n")
        self.assertEqual(list(d), ["", "sec"])
        self.assertEqual(d["sec"], {"x": "1"})

    def test_quoted_value_keeps_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_value_followed_by_comment(self):
        d = parse('name = "real" ; a comment\n')
        self.assertEqual(d[""]["name"], "real")

    def test_quoted_value_escapes(self):
        d = parse('msg = "say \\"hi\\" \\\\ path"\n')
        self.assertEqual(d[""]["msg"], 'say "hi" \\ path')

    def test_continuation_line(self):
        d = parse("msg = hello \\\n    world\n")
        self.assertEqual(d[""]["msg"], "hello world")

    def test_continuation_strips_leading_whitespace_only(self):
        d = parse("msg = a \\\n   b\n[u]\nk = v\n")
        self.assertEqual(d[""]["msg"], "a b")
        self.assertEqual(d["u"], {"k": "v"})

    def test_invalid_line_raises_with_line_number(self):
        with self.assertRaises(ValueError) as cm:
            parse("ok = 1\nbadline here\n")
        self.assertIn("line 2", str(cm.exception))

    def test_line_number_counts_from_one_across_continuations(self):
        with self.assertRaises(ValueError) as cm:
            parse("[sec]\ncont = a \\\n  b\noops\n")
        self.assertIn("line 4", str(cm.exception))

    def test_unterminated_quote_raises(self):
        with self.assertRaises(ValueError) as cm:
            parse('x = "abc\n')
        self.assertIn("line 1", str(cm.exception))

    def test_repeated_key_keeps_last(self):
        d = parse("[s]\nk = 1\nk = 2\n")
        self.assertEqual(d["s"]["k"], "2")

    def test_keys_and_values_stripped(self):
        d = parse("  key  =   value  \n")
        self.assertEqual(d[""]["key"], "value")


if __name__ == "__main__":
    unittest.main()