import unittest
from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")

    def test_inline_comments(self):
        d = parse("baud = 115200 ; default\nport = /dev/tty#0\n")
        self.assertEqual(d[""]["baud"], "115200")
        self.assertEqual(d[""]["port"], "/dev/tty#0")

    def test_hash_without_leading_space_is_not_a_comment(self):
        d = parse("tag = a#b\n")
        self.assertEqual(d[""]["tag"], "a#b")

    def test_full_line_comments(self):
        d = parse("; header\n# also comment\nkey = v\n")
        self.assertEqual(d[""], {"key": "v"})

    def test_quoted_value_keeps_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_value_with_trailing_comment(self):
        d = parse('name = "a ; b" ; real comment\n')
        self.assertEqual(d[""]["name"], "a ; b")

    def test_quoted_escapes(self):
        d = parse('name = "say \\"hi\\" and C:\\\\path"\n')
        self.assertEqual(d[""]["name"], 'say "hi" and C:\\path')

    def test_line_continuation(self):
        d = parse("greeting = hello \\\n   world\n")
        self.assertEqual(d[""]["greeting"], "hello world")

    def test_continuation_in_section_and_multi_line(self):
        d = parse("[s]\nk = a\\\nb\\\nc\n")
        self.assertEqual(d["s"]["k"], "abc")

    def test_invalid_line_raises_with_line_number(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\n\nnot a pair\nx = 2\n")
        self.assertIn("line 3", str(cm.exception))

    def test_repeated_key_keeps_last(self):
        d = parse("k = 1\nk = 2\n")
        self.assertEqual(d[""]["k"], "2")

    def test_whitespace_stripped(self):
        d = parse("  key  =   value  \n")
        self.assertEqual(d[""]["key"], "value")


if __name__ == "__main__":
    unittest.main()