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
        d = parse("name = foo # comment\n")
        self.assertEqual(d[""]["name"], "foo")

    def test_comment_in_middle_of_value_kept(self):
        d = parse("path = C:\\dir;sub\n")
        self.assertEqual(d[""]["path"], "C:\\dir;sub")

    def test_whole_line_comments(self):
        d = parse("; one\n# two\nk = v\n[sec]\n; three\n")
        self.assertEqual(d, {"": {"k": "v"}, "sec": {}})

    def test_double_quoted_value(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_value_with_trailing_comment(self):
        d = parse('name = "a ; b" ; real comment\n')
        self.assertEqual(d[""]["name"], "a ; b")

    def test_quoted_escapes(self):
        d = parse(r'p = "say \"hi\" \\ end"')
        self.assertEqual(d[""]["p"], 'say "hi" \\ end')

    def test_line_continuation(self):
        d = parse("[sec]\nmsg = hello \\\n    world\n")
        self.assertEqual(d["sec"]["msg"], "hello world")

    def test_line_continuation_multiple(self):
        d = parse("msg = a \\\nb \\\nc\n")
        self.assertEqual(d[""]["msg"], "a b c")

    def test_continuation_inside_quotes(self):
        d = parse('msg = "one \\\n  two"\n')
        self.assertEqual(d[""]["msg"], "one two")

    def test_invalid_line_raises_with_line_number(self):
        with self.assertRaises(ValueError) as cm:
            parse("ok = 1\nbad line here\n")
        self.assertIn("line 2", str(cm.exception))

    def test_invalid_line_number_with_comment_and_continuation(self):
        text = "; comment\nk = \\\n  v\n[uart]\nbad line\n"
        with self.assertRaises(ValueError) as cm:
            parse(text)
        self.assertIn("line 5", str(cm.exception))

    def test_repeated_key_keeps_last(self):
        d = parse("[s]\nk = 1\nk = 2\n")
        self.assertEqual(d["s"]["k"], "2")

    def test_keys_and_values_stripped(self):
        d = parse("  key   =   value  \n")
        self.assertEqual(d[""]["key"], "value")

    def test_empty_value(self):
        d = parse("k =\n")
        self.assertEqual(d[""]["k"], "")


if __name__ == "__main__":
    unittest.main()