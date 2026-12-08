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

    def test_hash_without_space_kept(self):
        d = parse("color=#ff0000\n")
        self.assertEqual(d[""]["color"], "#ff0000")

    def test_full_line_comments(self):
        d = parse("; top\n# another\na = 1 ; x\n")
        self.assertEqual(d, {"": {"a": "1"}})

    def test_quoted_value_keeps_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_with_trailing_comment(self):
        d = parse('name = "v" ; comment # more\n')
        self.assertEqual(d[""]["name"], "v")

    def test_quoted_escapes(self):
        d = parse('p = "say \\"hi\\""\npath = "c:\\\\temp"\n')
        self.assertEqual(d[""]["p"], 'say "hi"')
        self.assertEqual(d[""]["path"], "c:\\temp")

    def test_quoted_empty(self):
        d = parse('name = ""\n')
        self.assertEqual(d[""]["name"], "")

    def test_continuation(self):
        d = parse("msg = hello \\\n   world\n")
        self.assertEqual(d[""]["msg"], "hello world")

    def test_continuation_multiple(self):
        d = parse("msg = a \\\nb \\\n  c\n")
        self.assertEqual(d[""]["msg"], "a b c")

    def test_continuation_in_section(self):
        d = parse("[s]\nkey = one\\\ntwo\n")
        self.assertEqual(d["s"]["key"], "onetwo")

    def test_bad_line_raises_with_number(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\nbad line here\n")
        self.assertIn("line 2", str(cm.exception))

    def test_bad_line_number_counts_original(self):
        with self.assertRaises(ValueError) as cm:
            parse("; comment\n\n[s]\nnope\n")
        self.assertIn("line 4", str(cm.exception))

    def test_blank_lines_and_whitespace(self):
        d = parse("  a  =  1  \n\n[s]\n  b=2\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["s"]["b"], "2")

    def test_repeated_key_keeps_last(self):
        d = parse("a = 1\na = 2\n")
        self.assertEqual(d[""]["a"], "2")

    def test_value_with_equals(self):
        d = parse("expr = a=b=c\n")
        self.assertEqual(d[""]["expr"], "a=b=c")


if __name__ == "__main__":
    unittest.main()