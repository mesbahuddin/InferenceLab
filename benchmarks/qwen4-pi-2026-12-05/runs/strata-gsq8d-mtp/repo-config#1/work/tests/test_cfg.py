import unittest
from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")

    def test_inline_semicolon_comment(self):
        d = parse("[uart]\nbaud = 115200 ; default\n")
        self.assertEqual(d["uart"]["baud"], "115200")

    def test_inline_hash_comment(self):
        d = parse("[uart]\nbaud = 115200 # default\n")
        self.assertEqual(d["uart"]["baud"], "115200")

    def test_hash_without_leading_space_is_part_of_value(self):
        d = parse("url = http://example.com/#frag\n")
        self.assertEqual(d[""]["url"], "http://example.com/#frag")

    def test_full_line_comments(self):
        d = parse("# comment\n; another\na = 1\n")
        self.assertEqual(d[""], {"a": "1"})

    def test_quoted_value_keeps_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_comment_after_closing_quote(self):
        d = parse('name = "a ; b" ; trailing comment\n')
        self.assertEqual(d[""]["name"], "a ; b")

    def test_quoted_escapes(self):
        d = parse(r'name = "say \"hi\" ; ok"' + "\n")
        self.assertEqual(d[""]["name"], 'say "hi" ; ok')
        d = parse(r'path = "C:\\dir"' + "\n")
        self.assertEqual(d[""]["path"], r"C:\dir")

    def test_line_continuation(self):
        d = parse("msg = hello \\\n   world\n")
        self.assertEqual(d[""]["msg"], "hello world")

    def test_line_continuation_multiple(self):
        d = parse("msg = a \\\nb \\\n  c\n")
        self.assertEqual(d[""]["msg"], "a b c")

    def test_continuation_with_quoted_value(self):
        d = parse('msg = "he\\\n  llo"\n')
        self.assertEqual(d[""]["msg"], "hello")

    def test_invalid_line_raises_with_line_number(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\n[section]\nnot a key-value line\nb = 2\n")
        self.assertIn("line 3", str(cm.exception))

    def test_invalid_line_after_comment_still_counts_original(self):
        with self.assertRaises(ValueError) as cm:
            parse("# comment\n\njunk here\n")
        self.assertIn("line 3", str(cm.exception))

    def test_unterminated_quote_raises(self):
        with self.assertRaises(ValueError) as cm:
            parse('name = "oops\n')
        self.assertIn("line 1", str(cm.exception))

    def test_repeated_key_keeps_last(self):
        d = parse("[s]\nk = 1\nk = 2\n")
        self.assertEqual(d["s"]["k"], "2")

    def test_keys_and_values_stripped(self):
        d = parse("  spaced key   =   value   \n")
        self.assertEqual(d[""]["spaced key"], "value")

    def test_keys_before_section_go_to_empty_section(self):
        d = parse("top = 1\n[s]\nk = v\n")
        self.assertEqual(d[""], {"top": "1"})
        self.assertEqual(d["s"], {"k": "v"})


if __name__ == "__main__":
    unittest.main()