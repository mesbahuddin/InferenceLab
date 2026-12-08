import unittest
from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")

    # --- 1. Inline comments ---
    def test_inline_comment_semicolon(self):
        d = parse("baud = 115200 ; default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_inline_comment_hash(self):
        d = parse("baud = 115200 # default\n")
        self.assertEqual(d[""]["baud"], "115200")

    def test_comment_char_without_leading_space_is_kept(self):
        # ';' or '#' not preceded by whitespace does not start a comment.
        d = parse("name = a;b\n")
        self.assertEqual(d[""]["name"], "a;b")
        d = parse("name = a#b\n")
        self.assertEqual(d[""]["name"], "a#b")

    def test_whole_line_comment(self):
        d = parse("; a comment\n# another\nkey = v\n")
        self.assertEqual(d[""], {"key": "v"})

    def test_value_that_is_entirely_a_comment(self):
        # value after '=' is only whitespace + comment -> empty value
        d = parse("key = ; nothing here\n")
        self.assertEqual(d[""]["key"], "")
        d = parse("key = # nothing here\n")
        self.assertEqual(d[""]["key"], "")

    # --- 2. Double-quoted values ---
    def test_quoted_keeps_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_comment_after_closing_quote(self):
        d = parse('name = "value" ; trailing comment\n')
        self.assertEqual(d[""]["name"], "value")
        d = parse('name = "value" # trailing\n')
        self.assertEqual(d[""]["name"], "value")

    def test_quoted_escapes(self):
        d = parse(r'name = "a \" b"' + "\n")
        self.assertEqual(d[""]["name"], 'a " b')
        d = parse(r'name = "a \\ b"' + "\n")
        self.assertEqual(d[""]["name"], "a \\ b")

    def test_quoted_empty(self):
        d = parse('name = ""\n')
        self.assertEqual(d[""]["name"], "")

    def test_unterminated_quote_raises(self):
        with self.assertRaises(ValueError) as cm:
            parse('name = "abc\n')
        self.assertIn("line 1", str(cm.exception))

    # --- 3. Line continuation ---
    def test_continuation(self):
        # 'key = a \' -> remove backslash -> 'key = a ' + 'part2' = 'key = a part2'
        d = parse("key = a \\\n    part2\n")
        self.assertEqual(d[""]["key"], "a part2")

    def test_continuation_strips_leading_whitespace(self):
        # 'key = a\' -> 'key = a' + 'b' = 'key = ab'
        d = parse("key = a\\\nb\n")
        self.assertEqual(d[""]["key"], "ab")

    def test_continuation_multiple_lines(self):
        # 'key = a \' -> 'key = a ' + 'b \' = 'key = a b \' -> 'key = a b ' + 'c' = 'key = a b c'
        d = parse("key = a \\\n b \\\n c\n")
        self.assertEqual(d[""]["key"], "a b c")

    def test_continuation_then_comment(self):
        # joined -> 'key = a b ; comment' -> comment stripped -> 'a b'
        d = parse("key = a \\\n b ; comment\n")
        self.assertEqual(d[""]["key"], "a b")

    # --- 4. Invalid line raises ValueError with 'line N' ---
    def test_invalid_line_raises(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\nthis is not valid\n")
        self.assertIn("line 2", str(cm.exception))

    def test_invalid_line_number_counts_from_one(self):
        with self.assertRaises(ValueError) as cm:
            parse("# comment\n\n[uart]\ngarbage line\n")
        self.assertIn("line 4", str(cm.exception))

    def test_empty_key_raises(self):
        with self.assertRaises(ValueError) as cm:
            parse(" = value\n")
        self.assertIn("line 1", str(cm.exception))

    # --- Whitespace stripping & repeated keys ---
    def test_keys_and_values_stripped(self):
        d = parse("   key   =   value   \n")
        self.assertEqual(d[""], {"key": "value"})

    def test_repeated_key_keeps_last(self):
        d = parse("key = first\nkey = second\n")
        self.assertEqual(d[""]["key"], "second")

    def test_section_name_stripped(self):
        d = parse("[  uart  ]\nbaud = 9600\n")
        self.assertIn("uart", d)
        self.assertEqual(d["uart"]["baud"], "9600")

    def test_keys_before_section_go_to_empty_section(self):
        d = parse("a = 1\nb = 2\n[s]\nc = 3\n")
        self.assertEqual(d[""], {"a": "1", "b": "2"})
        self.assertEqual(d["s"], {"c": "3"})

    def test_blank_and_comment_only(self):
        d = parse("\n\n; comment\n# comment\n")
        self.assertEqual(d, {"": {}})


if __name__ == "__main__":
    unittest.main()