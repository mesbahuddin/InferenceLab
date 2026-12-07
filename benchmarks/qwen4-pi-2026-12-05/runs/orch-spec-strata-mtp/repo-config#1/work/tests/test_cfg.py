import unittest

from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")

    # --- Rule 1: inline comments ---

    def test_inline_comment_with_space(self):
        d = parse("baud = 115200 ; default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_inline_hash_comment_with_space(self):
        d = parse("baud = 115200 # default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_no_space_hash_is_value(self):
        d = parse("url = a#b\n")
        self.assertEqual(d[""]["url"], "a#b")

    def test_no_space_semicolon_is_value(self):
        d = parse("tag = a;b\n")
        self.assertEqual(d[""]["tag"], "a;b")

    def test_full_line_comments(self):
        d = parse("; comment\n# another\nk = 1\n")
        self.assertEqual(d, {"": {"k": "1"}})

    def test_comment_immediately_after_equals_with_space(self):
        d = parse("k = ; note\n")
        self.assertEqual(d[""]["k"], "")

    def test_hash_immediately_after_equals_with_space(self):
        d = parse("k = # note\n")
        self.assertEqual(d[""]["k"], "")

    def test_tab_before_semicolon_is_comment(self):
        d = parse("k =\t;x\n")
        self.assertEqual(d[""]["k"], "")

    def test_space_before_semicolon_after_value_is_comment(self):
        d = parse("k = a ;c\n")
        self.assertEqual(d[""]["k"], "a")

    def test_semicolon_directly_after_equals_is_value(self):
        d = parse("k=;x\n")
        self.assertEqual(d[""]["k"], ";x")

    def test_hash_directly_after_equals_is_value(self):
        d = parse("k=#x\n")
        self.assertEqual(d[""]["k"], "#x")

    def test_semicolon_value_followed_by_inline_comment(self):
        d = parse("k=;x ; note\n")
        self.assertEqual(d[""]["k"], ";x")

    def test_hash_value_followed_by_inline_comment(self):
        d = parse("k=#x # c\n")
        self.assertEqual(d[""]["k"], "#x")

    def test_semicolon_value_with_tab_comment(self):
        d = parse("k=;x\t;c\n")
        self.assertEqual(d[""]["k"], ";x")

    def test_semicolon_value_without_comment_chars_unaffected(self):
        d = parse("k=;x;y\n")
        self.assertEqual(d[""]["k"], ";x;y")

    def test_inline_comment_after_section_header(self):
        d = parse("[uart] ; serial settings\nbaud = 1\n")
        self.assertEqual(d["uart"]["baud"], "1")

    def test_trailing_backslash_on_final_line_removed(self):
        d = parse("k = abc\\")
        self.assertEqual(d[""]["k"], "abc")

    def test_indented_comment(self):
        d = parse("   ; indented comment\nk = 1\n")
        self.assertEqual(d, {"": {"k": "1"}})

    def test_root_section_always_present(self):
        d = parse("[a]\nk = 1\n")
        self.assertIn("", d)
        self.assertEqual(d[""], {})

    # --- Rule 2: quoted values ---

    def test_quoted_value_keeps_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_comment_after_closing_quote(self):
        d = parse('name = "x" ; note\n')
        self.assertEqual(d[""]["name"], "x")

    def test_escaped_quote_and_backslash(self):
        d = parse('name = "say \\"hi\\" \\\\ end"\n')
        self.assertEqual(d[""]["name"], 'say "hi" \\ end')

    def test_quoted_value_not_stripped(self):
        d = parse('k = "  x  "\n')
        self.assertEqual(d[""]["k"], "  x  ")

    def test_empty_quoted_value(self):
        d = parse('k = ""\n')
        self.assertEqual(d[""]["k"], "")

    def test_unterminated_quote_raises(self):
        with self.assertRaisesRegex(ValueError, "line 1"):
            parse('k = "abc\n')

    def test_junk_after_closing_quote_raises(self):
        with self.assertRaisesRegex(ValueError, "line 1"):
            parse('k = "abc" junk\n')

    # --- Rule 3: line continuation ---

    def test_continuation(self):
        d = parse("msg = hello \\\n    world\n")
        self.assertEqual(d[""]["msg"], "hello world")

    def test_chained_continuation(self):
        d = parse("msg = a \\\n  b \\\n   c\n")
        self.assertEqual(d[""]["msg"], "a b c")

    def test_continuation_joins_before_comment_handling(self):
        # The comment on the second physical line still applies after joining.
        d = parse("msg = a \\\n  b ; note\n")
        self.assertEqual(d[""]["msg"], "a b")

    # --- Rule 4: malformed lines ---

    def test_garbage_line_raises_with_line_number(self):
        with self.assertRaisesRegex(ValueError, "line 2"):
            parse("a = 1\ngarbage\n")

    def test_empty_key_raises(self):
        with self.assertRaisesRegex(ValueError, "line 1"):
            parse("= value\n")

    def test_unclosed_section_raises(self):
        with self.assertRaisesRegex(ValueError, "line 3"):
            parse("[ok]\nk = 1\n[unclosed\n")

    def test_error_line_number_after_continuations(self):
        # Lines 1-2 join; the malformed `= bad` is physical line 3.
        with self.assertRaisesRegex(ValueError, "line 3"):
            parse("a = 1 \\\n  2\n= bad\n")

    def test_error_line_number_of_continuation_itself(self):
        # The malformed joined segment reports its FIRST physical line.
        with self.assertRaisesRegex(ValueError, "line 1"):
            parse("garbage \\\n  still garbage\n")

    # --- Rule 5: stripping, repeats, sections ---

    def test_keys_and_values_stripped(self):
        d = parse("  key  =   value  \n")
        self.assertEqual(d[""]["key"], "value")

    def test_empty_value(self):
        d = parse("k =\n")
        self.assertEqual(d[""]["k"], "")

    def test_repeated_key_keeps_last(self):
        d = parse("k = 1\nk = 2\n")
        self.assertEqual(d[""]["k"], "2")

    def test_section_name_stripped_and_reopened(self):
        d = parse("[ a ]\nk = 1\n[ b ]\nx = 2\n[ a ]\nk = 3\n")
        self.assertEqual(d["a"], {"k": "3"})
        self.assertEqual(d["b"], {"x": "2"})

    def test_reopen_key_repeated_across_sections(self):
        d = parse("[a]\ndup = 1\n[b]\ndup = 2\n[a]\ndup = 3\n")
        self.assertEqual(d["a"]["dup"], "3")
        self.assertEqual(d["b"]["dup"], "2")


if __name__ == "__main__":
    unittest.main()