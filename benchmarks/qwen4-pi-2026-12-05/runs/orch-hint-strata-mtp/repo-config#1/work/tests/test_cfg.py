import unittest

from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")

    # --- blank lines and whole-line comments ---

    def test_blank_and_comment_lines_skipped(self):
        d = parse("\n; comment\n# another\n\na = 1\n")
        self.assertEqual(d, {"": {"a": "1"}})

    def test_comment_with_leading_whitespace(self):
        d = parse("   ; indented comment\n   # also fine\na = 1\n")
        self.assertEqual(d, {"": {"a": "1"}})

    # --- inline comments ---

    def test_inline_comment_semicolon(self):
        d = parse("baud = 115200 ; default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_inline_comment_hash(self):
        d = parse("baud = 115200 # default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_comment_char_without_preceding_whitespace_kept(self):
        d = parse("url = a#b\n")
        self.assertEqual(d[""]["url"], "a#b")
        d = parse("p = x;y\n")
        self.assertEqual(d[""]["p"], "x;y")

    def test_comment_only_after_whitespace(self):
        d = parse("a = v ;c\n")  # space before ';' -> comment
        self.assertEqual(d[""]["a"], "v")
        d = parse("a = v;c\n")  # no space -> part of value
        self.assertEqual(d[""]["a"], "v;c")

    def test_value_becomes_empty_when_comment_eats_it(self):
        d = parse("a = ; just a comment\n")
        self.assertEqual(d[""]["a"], "")

    # --- quoted values ---

    def test_quoted_value_keeps_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_comment_after_closing_quote(self):
        d = parse('name = "x" ; note\n')
        self.assertEqual(d[""]["name"], "x")
        d = parse('name = "x" # note\n')
        self.assertEqual(d[""]["name"], "x")

    def test_quoted_value_preserves_inner_whitespace(self):
        d = parse('name = "  padded  "\n')
        self.assertEqual(d[""]["name"], "  padded  ")

    def test_quoted_value_escapes(self):
        d = parse('q = "say \\"hi\\""\n')
        self.assertEqual(d[""]["q"], 'say "hi"')
        d = parse('p = "C:\\path"\n')  # text: p = "C:\path"
        self.assertEqual(d[""]["p"], "C:\\path")
        # backslash before other chars is kept literally
        d = parse('r = "a\\db"\n')  # text: r = "a\db"
        self.assertEqual(d[""]["r"], "a\\db")

    def test_empty_quoted_value(self):
        d = parse('name = ""\n')
        self.assertEqual(d[""]["name"], "")

    def test_unterminated_quote_raises(self):
        with self.assertRaises(ValueError):
            parse('name = "oops\n')

    def test_trailing_junk_after_quoted_value_raises(self):
        with self.assertRaises(ValueError):
            parse('name = "x" junk\n')

    # --- line continuation ---

    def test_continuation_joins_lines(self):
        d = parse("msg = one \\\n  two\n")
        self.assertEqual(d[""]["msg"], "one two")

    def test_continuation_chains(self):
        d = parse("msg = one \\\n  two \\\n  three\n")
        self.assertEqual(d[""]["msg"], "one two three")

    def test_comment_on_continued_line(self):
        d = parse("a = one \\\n  two ; note\nb = 2\n")
        self.assertEqual(d[""]["a"], "one two")
        self.assertEqual(d[""]["b"], "2")

    def test_continuation_with_quoted_value(self):
        d = parse('s = "part1 \\\n  part2"\n')
        self.assertEqual(d[""]["s"], "part1 part2")

    def test_continuation_with_trailing_whitespace_after_backslash(self):
        d = parse("a = x\\   \n  y\n")
        self.assertEqual(d[""]["a"], "xy")

    def test_trailing_backslash_at_end_of_text_dropped(self):
        d = parse("a = x\\")
        self.assertEqual(d[""]["a"], "x")

    def test_trailing_backslash_with_whitespace_at_end_of_text_dropped(self):
        d = parse("a = x\\   ")
        self.assertEqual(d[""]["a"], "x")

    def test_backslash_midline_is_not_continuation(self):
        d = parse("p = a\\b = c\n")  # no trailing backslash; whole thing is key/value
        self.assertEqual(d[""]["p"], "a\\b = c")

    # --- errors and line numbers ---

    def test_bogus_line_raises(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\nbogus\n")
        self.assertIn("line 2", str(cm.exception))

    def test_empty_key_raises(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\n\n\n= 5\n")
        self.assertIn("line 4", str(cm.exception))

    def test_error_line_counts_comments_and_blanks(self):
        with self.assertRaises(ValueError) as cm:
            parse("# c\n\n; c2\nbad line\n")
        self.assertIn("line 4", str(cm.exception))

    def test_error_line_uses_continuation_start(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1 \\\n  continued\n= bad\n")
        self.assertIn("line 3", str(cm.exception))

    def test_continuation_itself_can_be_invalid_line_numbered_at_start(self):
        # The logical line starts at line 1, so a bogus key reports line 1.
        with self.assertRaises(ValueError) as cm:
            parse("= 1 \\\n  continued\n")
        self.assertIn("line 1", str(cm.exception))

    def test_missing_section_bracket_raises(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\n[unclosed\n")
        self.assertIn("line 2", str(cm.exception))

    # --- sections and keys ---

    def test_section_header_trailing_comment(self):
        d = parse("[uart] ; serial\nbaud = 9600\n")
        self.assertEqual(d["uart"], {"baud": "9600"})

    def test_section_header_hash_comment(self):
        d = parse("[uart] # serial\nbaud = 9600\n")
        self.assertEqual(d["uart"], {"baud": "9600"})

    def test_repeated_key_keeps_last(self):
        d = parse("a = 1\na = 2\n[sec]\nb = 1\nb = 2\n")
        self.assertEqual(d[""]["a"], "2")
        self.assertEqual(d["sec"]["b"], "2")

    def test_empty_value(self):
        d = parse("a =\nb = \n")
        self.assertEqual(d[""]["a"], "")
        self.assertEqual(d[""]["b"], "")

    def test_keys_and_unquoted_values_stripped(self):
        d = parse("  spaced key  =   some value   \n")
        self.assertEqual(d[""]["spaced key"], "some value")

    def test_keys_before_any_section_go_to_empty_section(self):
        d = parse("x = 1\n[sec]\ny = 2\nz = 3\n")
        self.assertEqual(d[""], {"x": "1"})
        self.assertEqual(d["sec"], {"y": "2", "z": "3"})


if __name__ == "__main__":
    unittest.main()