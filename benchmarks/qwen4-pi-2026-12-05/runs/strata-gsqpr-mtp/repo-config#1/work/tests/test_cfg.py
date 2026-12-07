import unittest
from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")

    def test_inline_comment_after_whitespace(self):
        d = parse("[uart]\nbaud = 115200 ; default\n")
        self.assertEqual(d["uart"]["baud"], "115200")
        d = parse("port = COM1 #windows name\n")
        self.assertEqual(d[""]["port"], "COM1")

    def test_attached_comment_chars_kept(self):
        d = parse("val = 115200;default\n")
        self.assertEqual(d[""]["val"], "115200;default")

    def test_whole_line_comments(self):
        d = parse("; comment\n# another\na = 1\n")
        self.assertEqual(d, {"": {"a": "1"}})

    def test_double_quoted(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_comment_after_closing_quote(self):
        d = parse('name = "real" ; trailing comment\n')
        self.assertEqual(d[""]["name"], "real")

    def test_quoted_escapes(self):
        d = parse(r'q = "say \"hi\" ok"' + "\n")
        self.assertEqual(d[""]["q"], 'say "hi" ok')
        d = parse(r'p = "C:\\dir"' + "\n")
        self.assertEqual(d[""]["p"], "C:\\dir")

    def test_line_continuation(self):
        d = parse("msg = hello \\\n  world\n")
        self.assertEqual(d[""]["msg"], "hello world")
        d = parse("a = 1 \\\n# still joined\n")
        self.assertEqual(d[""]["a"], "1")
        d = parse("list = a, \\\n  b, c\n")
        self.assertEqual(d[""]["list"], "a, b, c")

    def test_bad_line_raises_with_line_number(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\n\noops\n")
        self.assertIn("line 3", str(cm.exception))
        with self.assertRaises(ValueError) as cm:
            parse("ok = 1\n[uart]\ngarbage here\n")
        self.assertIn("line 3", str(cm.exception))

    def test_repeated_key_keeps_last(self):
        d = parse("a = 1\na = 2\n")
        self.assertEqual(d[""]["a"], "2")

    def test_keys_and_values_stripped(self):
        d = parse("  key   =   value  \n")
        self.assertEqual(d[""]["key"], "value")

    def test_empty_value(self):
        d = parse("key =\n")
        self.assertEqual(d[""]["key"], "")


if __name__ == "__main__":
    unittest.main()