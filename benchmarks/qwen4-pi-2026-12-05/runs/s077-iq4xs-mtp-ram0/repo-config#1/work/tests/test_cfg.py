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

    def test_comment_only_lines(self):
        d = parse("; header\n# also header\na = 1\n")
        self.assertEqual(d, {"": {"a": "1"}})

    def test_semicolon_without_leading_space_is_part_of_value(self):
        d = parse("url = http://x;a\n")
        self.assertEqual(d[""]["url"], "http://x;a")

    def test_quoted_value_keeps_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_value_comment_after_closing_quote(self):
        d = parse('name = "a" ; trailing comment\n')
        self.assertEqual(d[""]["name"], "a")

    def test_quoted_escapes(self):
        d = parse('name = "say \\"hi\\" \\\\ path"\n')
        self.assertEqual(d[""]["name"], 'say "hi" \\ path')

    def test_continuation(self):
        d = parse("msg = hello \\\n    world\n")
        self.assertEqual(d[""]["msg"], "hello world")

    def test_continuation_multiple(self):
        d = parse("msg = a\\\nb\\\nc\n")
        self.assertEqual(d[""]["msg"], "abc")

    def test_invalid_line_raises_with_line_number(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\noops\nb = 2\n")
        self.assertIn("line 2", str(cm.exception))

    def test_repeated_key_keeps_last(self):
        d = parse("a = 1\na = 2\n")
        self.assertEqual(d[""]["a"], "2")

    def test_keys_and_values_stripped(self):
        d = parse("  key  =   value  \n")
        self.assertEqual(d[""]["key"], "value")


if __name__ == "__main__":
    unittest.main()