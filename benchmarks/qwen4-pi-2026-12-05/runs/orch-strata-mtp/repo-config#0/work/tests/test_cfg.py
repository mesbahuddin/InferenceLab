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
        d = parse("url = a#b\n")
        self.assertEqual(d[""]["url"], "a#b")

    def test_semicolon_without_space_kept(self):
        d = parse("url = a;b\n")
        self.assertEqual(d[""]["url"], "a;b")

    def test_whole_line_comments(self):
        d = parse("; top\n# also\n   ; indented comment\nx = 1\n")
        self.assertEqual(d[""], {"x": "1"})

    def test_section_inline_comment(self):
        d = parse("[uart] ; x\nbaud = 9600\n")
        self.assertEqual(d["uart"]["baud"], "9600")

    def test_quoted_value_with_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_escapes(self):
        d = parse('s = "say \\"hi\\" ok"\n')
        self.assertEqual(d[""]["s"], 'say "hi" ok')
        d = parse('p = "C:\\\\path"\n')
        self.assertEqual(d[""]["p"], "C:\\path")

    def test_quoted_other_backslash_kept(self):
        d = parse('s = "a\\nb"\n')
        self.assertEqual(d[""]["s"], "a\\nb")

    def test_comment_after_closing_quote(self):
        d = parse('name = "v" ; done\n')
        self.assertEqual(d[""]["name"], "v")
        d = parse('name = "v" # done\n')
        self.assertEqual(d[""]["name"], "v")

    def test_quoted_value_not_stripped(self):
        d = parse('x = "  a "\n')
        self.assertEqual(d[""]["x"], "  a ")

    def test_continuation(self):
        d = parse("msg = hello \\\n  world\n")
        self.assertEqual(d[""]["msg"], "hello world")

    def test_continuation_chain(self):
        d = parse("a = 1 \\\n + 2 \\\n + 3\n")
        self.assertEqual(d[""]["a"], "1 + 2 + 3")

    def test_continuation_backslash_final_line_removed(self):
        d = parse("a = 1 \\")
        self.assertEqual(d[""]["a"], "1")

    def test_line_numbers_count_physical_lines(self):
        text = "good = 1 \\\n  still good\nbad line here\n"
        with self.assertRaises(ValueError) as cm:
            parse(text)
        self.assertIn("line 3", str(cm.exception))

    def test_bad_line_error(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\nno equals\n")
        self.assertIn("line 2", str(cm.exception))

    def test_empty_key_error(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\n  = 2\n")
        self.assertIn("line 2", str(cm.exception))

    def test_unclosed_section_error(self):
        with self.assertRaises(ValueError) as cm:
            parse("[uart\n")
        self.assertIn("line 1", str(cm.exception))

    def test_unterminated_quote_error(self):
        with self.assertRaises(ValueError) as cm:
            parse('x = "abc\n')
        self.assertIn("line 1", str(cm.exception))

    def test_garbage_after_closing_quote_error(self):
        with self.assertRaises(ValueError) as cm:
            parse('x = "v" junk\n')
        self.assertIn("line 1", str(cm.exception))

    def test_repeated_key_last_wins(self):
        d = parse("[s]\nk = 1\nk = 2\n")
        self.assertEqual(d["s"]["k"], "2")

    def test_keys_before_section_in_empty_string(self):
        d = parse("top = yes\n[s]\nk = v\n")
        self.assertEqual(d[""]["top"], "yes")
        self.assertEqual(d["s"]["k"], "v")


if __name__ == "__main__":
    unittest.main()