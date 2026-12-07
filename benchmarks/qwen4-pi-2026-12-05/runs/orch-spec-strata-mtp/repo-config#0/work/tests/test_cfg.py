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
        d = parse("baud = 115200 # default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_hash_without_preceding_whitespace_kept(self):
        d = parse("url = a#b\n")
        self.assertEqual(d[""]["url"], "a#b")

    def test_semicolon_without_preceding_whitespace_kept(self):
        d = parse("tag = x;y\n")
        self.assertEqual(d[""]["tag"], "x;y")

    def test_whole_line_comment_with_leading_spaces(self):
        d = parse("   ; hello\n   # world\na = 1\n")
        self.assertEqual(d, {"": {"a": "1"}})

    def test_quoted_value_with_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_comment_after_closing_quote(self):
        d = parse('name = "x y" ; note\n')
        self.assertEqual(d[""]["name"], "x y")

    def test_escaped_quote_inside_quotes(self):
        d = parse('name = "say \\"hi\\" ; ok"\n')
        self.assertEqual(d[""]["name"], 'say "hi" ; ok')

    def test_escaped_backslash_inside_quotes(self):
        d = parse('path = "a\\\\b"\n')
        self.assertEqual(d[""]["path"], "a\\b")

    def test_whitespace_preserved_inside_quotes(self):
        d = parse('name = "  spaced  "\n')
        self.assertEqual(d[""]["name"], "  spaced  ")

    def test_continuation_two_lines(self):
        d = parse("msg = hello \\\n  world\n")
        self.assertEqual(d[""]["msg"], "hello world")

    def test_continuation_chained(self):
        d = parse("msg = a \\\n  b \\\n  c\n")
        self.assertEqual(d[""]["msg"], "a b c")

    def test_continuation_with_open_quote(self):
        d = parse('k = "abc \\\n    def"\n')
        self.assertEqual(d, {"": {"k": "abc def"}})

    def test_trailing_backslash_on_last_line_removed(self):
        d = parse("a = b\\")
        self.assertEqual(d[""]["a"], "b")

    def test_no_equals_raises(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\nbadline\n")
        self.assertIn("line 2", str(cm.exception))

    def test_empty_key_raises(self):
        with self.assertRaises(ValueError) as cm:
            parse(" = 5\n")
        self.assertIn("line 1", str(cm.exception))

    def test_error_line_number_after_continuation(self):
        text = "a = 1 \\\n  2\nbadline here\n"
        with self.assertRaises(ValueError) as cm:
            parse(text)
        self.assertIn("line 3", str(cm.exception))

    def test_error_line_number_is_start_of_continuation(self):
        text = "a = 1\noops \\\n  still bad\n"
        with self.assertRaises(ValueError) as cm:
            parse(text)
        self.assertIn("line 2", str(cm.exception))

    def test_repeated_key_keeps_last(self):
        d = parse("[s]\nk = 1\nk = 2\n")
        self.assertEqual(d["s"]["k"], "2")

    def test_empty_value(self):
        d = parse("k =\n")
        self.assertEqual(d[""]["k"], "")

    def test_keys_and_values_stripped(self):
        d = parse("  spaced key   =   some value  \n")
        self.assertEqual(d[""]["spaced key"], "some value")

    def test_sections_independent(self):
        d = parse("a = 1\n[x]\na = 2\n[y]\na = 3\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["x"]["a"], "2")
        self.assertEqual(d["y"]["a"], "3")


if __name__ == "__main__":
    unittest.main()