import unittest
from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")

    def test_inline_comments(self):
        d = parse("baud = 115200 ; default\nport = 8080 # http\n")
        self.assertEqual(d[""]["baud"], "115200")
        self.assertEqual(d[""]["port"], "8080")

    def test_hash_without_preceding_whitespace_kept(self):
        d = parse("url = a#b\ntag = x;y\n")
        self.assertEqual(d[""]["url"], "a#b")
        self.assertEqual(d[""]["tag"], "x;y")

    def test_full_line_comments(self):
        d = parse("; comment\n# another\n   ; indented comment\n   # indented\na = 1\n")
        self.assertEqual(d[""], {"a": "1"})

    def test_quoted_value_with_comment_chars_inside(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_value_escapes(self):
        d = parse('q = "say \\"hi\\""\nb = "c:\\\\" \n')
        self.assertEqual(d[""]["q"], 'say "hi"')
        # "c:\\" -> 'c:\' ; note the source line ends with a quoted \\
        self.assertEqual(d[""]["b"], "c:\\")

    def test_comment_after_closing_quote(self):
        d = parse('name = "value" ; trailing comment\nx = "v" # hash comment\n')
        self.assertEqual(d[""]["name"], "value")
        self.assertEqual(d[""]["x"], "v")

    def test_unterminated_quote_error(self):
        with self.assertRaises(ValueError) as cm:
            parse('name = "oops\n')
        self.assertIn("line 1", str(cm.exception))

    def test_unexpected_text_after_quote_error(self):
        with self.assertRaises(ValueError) as cm:
            parse('name = "oops" junk\n')
        self.assertIn("line 1", str(cm.exception))

    def test_continuation_lines(self):
        d = parse("msg = hello \\\n   world\n")
        self.assertEqual(d[""]["msg"], "hello world")

    def test_continuation_multiline_chain(self):
        d = parse("msg = a \\\nb \\\n   c\n")
        self.assertEqual(d[""]["msg"], "a b c")

    def test_continuation_strips_leading_whitespace(self):
        # backslash removed, next line's leading whitespace stripped (no space added)
        d = parse("msg = a \\\n        b \\\n                c\n")
        self.assertEqual(d[""]["msg"], "a b c")

    def test_trailing_backslash_on_last_line_removed(self):
        d = parse("msg = end\\\n")
        self.assertEqual(d[""]["msg"], "end")

    def test_error_line_number(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\n[sec]\ngood = 2\nthis is bad\n")
        self.assertIn("line 4", str(cm.exception))

    def test_error_after_continuation_counts_physical_lines(self):
        with self.assertRaises(ValueError) as cm:
            parse("msg = hello \\\n   world \\\n   bad line\nnope\n")
        # the continued logical line (1-3) joins into a valid key = value;
        # the error is the plain bad line at physical line 4:
        self.assertIn("line 4", str(cm.exception))
        with self.assertRaises(ValueError) as cm2:
            parse("msg = hello \\\n   world\nbad line here\n")
        self.assertIn("line 3", str(cm2.exception))

    def test_empty_key_error(self):
        with self.assertRaises(ValueError) as cm:
            parse("   = orphan\n")
        self.assertIn("line 1", str(cm.exception))

    def test_repeated_key_keeps_last(self):
        d = parse("[s]\nk = 1\nk = 2\n")
        self.assertEqual(d["s"]["k"], "2")

    def test_keys_before_section_go_to_empty_section(self):
        d = parse("top = 1\n[sec]\nk = 2\n")
        self.assertIn("", d)
        self.assertEqual(d[""]["top"], "1")
        self.assertEqual(d["sec"]["k"], "2")

    def test_section_header_inline_comment(self):
        d = parse("[uart]  ; serial\nbaud = 9600\n")
        self.assertIn("uart", d)
        self.assertEqual(d["uart"]["baud"], "9600")

    def test_section_names_stripped(self):
        d = parse("[  uart  ]\nx = 1\n")
        self.assertIn("uart", d)
        self.assertEqual(d["uart"]["x"], "1")


if __name__ == "__main__":
    unittest.main()