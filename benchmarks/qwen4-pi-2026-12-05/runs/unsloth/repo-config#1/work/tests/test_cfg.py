import unittest

from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")

    # -- 1. inline comments -------------------------------------------------
    def test_inline_comment_semicolon(self):
        d = parse("baud = 115200 ; default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_inline_comment_hash(self):
        d = parse("baud = 115200 # default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_comment_char_without_preceding_space_is_kept(self):
        # A ';' or '#' only starts a comment when it follows whitespace.
        d = parse("baud = 115200;default\n")
        self.assertEqual(d[""]["baud"], "115200;default")

    def test_whole_line_comments(self):
        d = parse("; a comment\n# another\na = 1\n")
        self.assertEqual(d, {"": {"a": "1"}})

    # -- 2. double-quoted values -------------------------------------------
    def test_quoted_value_keeps_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_value_comment_after_closing_quote(self):
        d = parse('name = "a ; b" ; trailing\n')
        self.assertEqual(d[""]["name"], "a ; b")

    def test_quoted_value_escapes(self):
        # Inside quotes \" is a quote and \\ is a backslash.
        d = parse('name = "say \\"hi\\" and \\\\ path"\n')
        self.assertEqual(d[""]["name"], 'say "hi" and \\ path')

    # -- 3. line continuation ----------------------------------------------
    def test_line_continuation(self):
        d = parse("path = a \\\n  b\n")
        self.assertEqual(d[""]["path"], "a b")

    def test_line_continuation_multiple(self):
        d = parse("path = a \\\n  b \\\n  c\n")
        self.assertEqual(d[""]["path"], "a b c")

    # -- 4. errors and misc -------------------------------------------------
    def test_invalid_line_raises_value_error(self):
        with self.assertRaises(ValueError) as ctx:
            parse("[s]\nkey = val\ninvalid\n")
        self.assertIn("line 3", str(ctx.exception))

    def test_invalid_line_number_is_one_indexed(self):
        with self.assertRaises(ValueError) as ctx:
            parse("oops\n")
        self.assertIn("line 1", str(ctx.exception))

    def test_repeated_key_keeps_last_value(self):
        d = parse("a = 1\na = 2\n")
        self.assertEqual(d[""]["a"], "2")

    def test_keys_and_unquoted_values_are_stripped(self):
        d = parse("  key   =   value   \n")
        self.assertEqual(d[""]["key"], "value")


if __name__ == "__main__":
    unittest.main()