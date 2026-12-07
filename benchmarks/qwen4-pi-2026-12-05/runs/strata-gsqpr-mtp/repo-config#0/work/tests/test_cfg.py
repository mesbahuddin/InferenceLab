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

    def test_comment_char_without_leading_whitespace_is_kept(self):
        d = parse("mode = ;fast\n")
        self.assertEqual(d[""]["mode"], ";fast")

    def test_whole_line_comments(self):
        d = parse("; comment\n# comment\na = 1\n")
        self.assertEqual(d[""], {"a": "1"})

    def test_quoted_value_keeps_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_value_with_comment_after_quote(self):
        d = parse('name = "a ; b # c" ; real comment\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_escapes(self):
        d = parse('name = "a \\" b \\\\ c"\n')
        self.assertEqual(d[""]["name"], 'a " b \\ c')

    def test_quoted_value_may_contain_equals(self):
        d = parse('name = "a = b"\n')
        self.assertEqual(d[""]["name"], "a = b")

    def test_inline_comment_after_continuation(self):
        # continuation is resolved first, then the inline comment is stripped
        d = parse("name = a ;\
   b\n")
        self.assertEqual(d[""]["name"], "a")

    def test_line_continuation_joins_lines(self):
        d = parse("name = hel\\\nlo\n")
        self.assertEqual(d[""]["name"], "hello")

    def test_line_continuation_strips_leading_whitespace(self):
        d = parse("name = a\\\n    b   \n")
        self.assertEqual(d[""]["name"], "ab")

    def test_backslash_not_at_line_end_is_kept(self):
        d = parse("path = C:\\dir\n")
        self.assertEqual(d[""]["path"], "C:\\dir")

    def test_invalid_line_raises_with_line_number(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\nthis is not valid\n")
        self.assertIn("line 2", str(cm.exception))

    def test_invalid_line_number_counts_from_one(self):
        with self.assertRaises(ValueError) as cm:
            parse("# comment\n\nbad line\n")
        self.assertIn("line 3", str(cm.exception))

    def test_keys_and_values_stripped(self):
        d = parse("  key  =   value  \n")
        self.assertEqual(d[""]["key"], "value")

    def test_repeated_key_keeps_last(self):
        d = parse("a = 1\na = 2\n")
        self.assertEqual(d[""]["a"], "2")

    def test_keys_before_section_go_to_empty_section(self):
        d = parse("top = 1\n[s]\nk = v\n")
        self.assertEqual(d[""]["top"], "1")
        self.assertEqual(d["s"]["k"], "v")


if __name__ == "__main__":
    unittest.main()