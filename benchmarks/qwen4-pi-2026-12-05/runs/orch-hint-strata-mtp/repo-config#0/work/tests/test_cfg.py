import unittest

from cfg import parse


class TestBasics(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")

    def test_keys_before_section_go_to_empty_section(self):
        d = parse("top = yes\n[s]\nk = v\n")
        self.assertEqual(d[""], {"top": "yes"})
        self.assertEqual(d["s"], {"k": "v"})

    def test_keys_and_values_are_stripped(self):
        d = parse("  key  =   spaced value  \n")
        self.assertEqual(d[""]["key"], "spaced value")

    def test_repeated_key_keeps_last_value(self):
        d = parse("[s]\nk = 1\nk = 2\n")
        self.assertEqual(d["s"]["k"], "2")

    def test_repeated_key_across_sections(self):
        d = parse("[a]\nk = 1\n[b]\nk = 2\n")
        self.assertEqual(d["a"]["k"], "1")
        self.assertEqual(d["b"]["k"], "2")


class TestComments(unittest.TestCase):
    def test_semicolon_comment_preceded_by_whitespace(self):
        d = parse("baud = 115200 ; default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_hash_comment_preceded_by_whitespace(self):
        d = parse("baud = 115200   # default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_hash_without_leading_whitespace_is_part_of_value(self):
        d = parse("url = a#b\n")
        self.assertEqual(d[""]["url"], "a#b")

    def test_semicolon_without_leading_whitespace_is_part_of_value(self):
        d = parse("tag = x;y\n")
        self.assertEqual(d[""]["tag"], "x;y")

    def test_whole_line_comments(self):
        text = "; a comment\n# another\n[s]\n; inside section\nk = v\n"
        d = parse(text)
        self.assertEqual(d[""], {})
        self.assertEqual(d["s"], {"k": "v"})

    def test_indented_full_line_comment(self):
        d = parse("   ; indented comment\nk = v\n")
        self.assertEqual(d[""], {"k": "v"})

    def test_section_header_with_trailing_comment(self):
        d = parse("[uart] ; serial config\nbaud = 9600\n")
        self.assertEqual(d["uart"], {"baud": "9600"})

    def test_section_header_with_hash_comment(self):
        d = parse("[uart] # serial\nbaud = 9600\n")
        self.assertEqual(d["uart"], {"baud": "9600"})


class TestQuotedValues(unittest.TestCase):
    def test_quotes_removed_and_comment_chars_kept(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_comment_after_closing_quote(self):
        d = parse('name = "x" ; note\n')
        self.assertEqual(d[""]["name"], "x")

    def test_comment_after_closing_quote_hash(self):
        d = parse('name = "x"  # note\n')
        self.assertEqual(d[""]["name"], "x")

    def test_escaped_quote_inside_quotes(self):
        d = parse('name = "say \\"hi\\""\n')
        self.assertEqual(d[""]["name"], 'say "hi"')

    def test_escaped_backslash_inside_quotes(self):
        d = parse('path = "C:\\\\temp"\n')
        self.assertEqual(d[""]["path"], "C:\\temp")

    def test_escaped_quote_does_not_close_value(self):
        d = parse('name = "a\\" ; real = b"\n')
        self.assertEqual(d[""]["name"], 'a" ; real = b')

    def test_quoted_value_may_contain_equals(self):
        d = parse('expr = "a = b"\n')
        self.assertEqual(d[""]["expr"], "a = b")

    def test_unterminated_quote_raises(self):
        with self.assertRaises(ValueError):
            parse('name = "oops\n')


class TestContinuation(unittest.TestCase):
    def test_two_line_continuation(self):
        d = parse("a = one \\\n    two\n")
        self.assertEqual(d[""]["a"], "one two")

    def test_three_line_continuation(self):
        d = parse("a = one \\\n    two \\\n    three\n")
        self.assertEqual(d[""]["a"], "one two three")

    def test_continuation_strips_leading_whitespace(self):
        d = parse("a = one \\\n\t\ttwo\n")
        self.assertEqual(d[""]["a"], "one two")

    def test_continuation_into_comment_keeps_value(self):
        # comment rules apply per logical line; the joined line has no comment
        d = parse("a = val\\\n ue\n")
        self.assertEqual(d[""]["a"], "value")


class TestErrors(unittest.TestCase):
    def _assert_line(self, text, n):
        with self.assertRaises(ValueError) as ctx:
            parse(text)
        self.assertIn("line %d" % n, str(ctx.exception))

    def test_plain_text_line(self):
        self._assert_line("justtext\n", 1)

    def test_empty_key(self):
        self._assert_line("= value\n", 1)

    def test_bad_line_number_in_middle(self):
        self._assert_line("a = 1\n[s]\njusttext\n", 3)

    def test_line_number_after_two_line_continuation(self):
        # The logical line starts on line 1; the invalid line is line 4.
        text = "a = one \\\n    two\n[s]\njusttext\n"
        self._assert_line(text, 4)

    def test_line_number_after_three_line_continuation(self):
        text = "a = one \\\n    two \\\n    three\n= bad\n"
        self._assert_line(text, 4)

    def test_continuation_still_parses_valid_value(self):
        # sanity check that continuation lines themselves are not flagged
        d = parse("a = x \\\n   y\nb = 2\n")
        self.assertEqual(d[""], {"a": "x y", "b": "2"})

    def test_text_after_section_header(self):
        self._assert_line("[sec] junk\n", 1)


if __name__ == "__main__":
    unittest.main()