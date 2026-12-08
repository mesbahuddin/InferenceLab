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
        d = parse("name = foo # note\n")
        self.assertEqual(d[""]["name"], "foo")

    def test_no_comment_without_leading_whitespace(self):
        d = parse("path = C:/dir;file\n")
        self.assertEqual(d[""]["path"], "C:/dir;file")

    def test_full_line_comments(self):
        d = parse("; comment\n# another\na = 1\n")
        self.assertEqual(d, {"": {"a": "1"}})

    def test_quoted_value_keeps_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_value_followed_by_comment(self):
        d = parse('name = "x" ; trailing\n')
        self.assertEqual(d[""]["name"], "x")

    def test_quoted_value_escapes(self):
        d = parse('name = "a\\"b\\\\c"\n')
        self.assertEqual(d[""]["name"], 'a"b\\c')

    def test_line_continuation(self):
        d = parse("msg = hello \\\n    world\n")
        self.assertEqual(d[""]["msg"], "hello world")

    def test_bad_line_raises_with_line_number(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\n\nnonsense\n")
        self.assertIn("line 3", str(cm.exception))

    def test_repeated_key_keeps_last(self):
        d = parse("a = 1\na = 2\n")
        self.assertEqual(d[""]["a"], "2")

    def test_key_and_value_stripped(self):
        d = parse("  a   =   1  \n")
        self.assertEqual(d[""]["a"], "1")


if __name__ == "__main__":
    unittest.main()