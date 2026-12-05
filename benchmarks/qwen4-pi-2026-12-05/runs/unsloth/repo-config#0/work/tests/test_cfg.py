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

    def test_comment_without_leading_whitespace_is_part_of_value(self):
        d = parse("name = a;b\n")
        self.assertEqual(d[""]["name"], "a;b")

    def test_full_line_comments(self):
        d = parse("; hello\n# world\nx = 1\n")
        self.assertEqual(d, {"": {"x": "1"}})

    def test_quoted_value_keeps_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_value_with_trailing_comment(self):
        d = parse('name = "a ; b" # note\n')
        self.assertEqual(d[""]["name"], "a ; b")

    def test_quoted_value_escapes(self):
        d = parse('name = "say \\"hi\\" \\\\ ok"\n')
        self.assertEqual(d[""]["name"], 'say "hi" \\ ok')

    def test_quoted_value_stripped_key_and_unquoted_padding(self):
        d = parse("  key  =   spaced  \n")
        self.assertEqual(d[""]["key"], "spaced")

    def test_line_continuation(self):
        d = parse("msg = hello \\\n    world\n")
        self.assertEqual(d[""]["msg"], "hello world")

    def test_line_continuation_multi(self):
        d = parse("msg = a\\\nb\\\nc\n")
        self.assertEqual(d[""]["msg"], "abc")

    def test_repeated_key_keeps_last(self):
        d = parse("x = 1\nx = 2\n")
        self.assertEqual(d[""]["x"], "2")

    def test_invalid_line_raises(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\nbad line here\n")
        self.assertIn("line 2", str(cm.exception))

    def test_invalid_line_number_counts_continued_lines(self):
        with self.assertRaises(ValueError) as cm:
            parse("[s]\na = 1\nb = 2 \\\n3\nnot a pair\n")
        self.assertIn("line 5", str(cm.exception))

    def test_section_after_comment(self):
        d = parse("[uart] ; port\nbaud = 9600\n")
        self.assertEqual(d["uart"]["baud"], "9600")


if __name__ == "__main__":
    unittest.main()