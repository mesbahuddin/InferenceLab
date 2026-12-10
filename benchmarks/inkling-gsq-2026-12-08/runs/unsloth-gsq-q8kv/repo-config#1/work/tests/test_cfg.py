import unittest
from cfg import parse

BS = chr(92)   # backslash
NL = chr(10)   # newline


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1" + NL + "[uart]" + NL + "baud = 9600" + NL)
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")


class TestCfgExtended(unittest.TestCase):
    def test_inline_comment_with_semicolon(self):
        d = parse("baud = 115200 ; default" + NL)
        self.assertEqual(d[""]["baud"], "115200")

    def test_inline_comment_with_hash(self):
        d = parse("baud = 115200 # default" + NL)
        self.assertEqual(d[""]["baud"], "115200")

    def test_comment_char_without_preceding_whitespace_kept(self):
        d = parse("name = a#b" + NL)
        self.assertEqual(d[""]["name"], "a#b")

    def test_whole_line_comment(self):
        d = parse("# comment" + NL + "; another" + NL + "a = 1" + NL)
        self.assertEqual(d[""]["a"], "1")

    def test_quoted_value_keeps_comment_characters(self):
        d = parse('name = "a ; b # c"' + NL)
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_value_with_trailing_comment(self):
        d = parse('name = "a ; b" ; trailing' + NL)
        self.assertEqual(d[""]["name"], "a ; b")

    def test_quoted_value_escapes(self):
        d = parse('name = "a' + BS + '"b' + BS + BS + 'c"' + NL)
        self.assertEqual(d[""]["name"], 'a"b' + BS + 'c')

    def test_line_continuation(self):
        text = "key = value1" + BS + NL + "  value2" + NL
        d = parse(text)
        self.assertEqual(d[""]["key"], "value1value2")

    def test_line_continuation_strips_next_line_leading_ws(self):
        text = "key = value1 " + BS + NL + "   value2" + NL
        d = parse(text)
        self.assertEqual(d[""]["key"], "value1 value2")

    def test_invalid_line_raises(self):
        with self.assertRaises(ValueError) as ctx:
            parse("a = 1" + NL + "bogus" + NL)
        self.assertIn("line 2", str(ctx.exception))

    def test_invalid_line_number_with_continuation(self):
        # Logical line starting at line 1 is invalid; error line is 1
        with self.assertRaises(ValueError) as ctx:
            parse("bogus" + BS + NL + "more" + NL)
        self.assertIn("line 1", str(ctx.exception))

    def test_repeated_key_keeps_last(self):
        d = parse("k = 1" + NL + "k = 2" + NL)
        self.assertEqual(d[""]["k"], "2")


if __name__ == "__main__":
    unittest.main()
