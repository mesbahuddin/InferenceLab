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

    def test_comment_without_space_is_kept(self):
        d = parse("baud = 115200;x\n")
        self.assertEqual(d[""]["baud"], "115200;x")

    def test_whole_line_comments(self):
        d = parse("; hello\n# world\na = 1\n")
        self.assertEqual(d, {"": {"a": "1"}})

    def test_quoted_value_keeps_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_value_with_trailing_comment(self):
        d = parse('name = "a ; b" ; real comment\n')
        self.assertEqual(d[""]["name"], "a ; b")

    def test_quoted_escapes(self):
        d = parse(r'name = "say \"hi\" \\ ok"' + "\n")
        self.assertEqual(d[""]["name"], 'say "hi" \\ ok')

    def test_line_continuation(self):
        d = parse("msg = hello \\\n    world\n")
        self.assertEqual(d[""]["msg"], "hello world")

    def test_line_continuation_multiple(self):
        d = parse("msg = a \\\n  b \\\n  c\n")
        self.assertEqual(d[""]["msg"], "a b c")

    def test_invalid_line_raises_with_line_number(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\n\nnot valid\n")
        self.assertIn("line 3", str(cm.exception))

    def test_invalid_line_number_counts_original_text(self):
        with self.assertRaises(ValueError) as cm:
            parse("msg = a \\\n  b\nbad line here\n")
        # The bad line is line 3 in the original text.
        self.assertIn("line 3", str(cm.exception))

    def test_repeat_key_keeps_last(self):
        d = parse("a = 1\na = 2\n[s]\na = 3\n")
        self.assertEqual(d[""]["a"], "2")
        self.assertEqual(d["s"]["a"], "3")

    def test_keys_and_values_stripped(self):
        d = parse("  key with space   =   some value  \n")
        self.assertEqual(d[""]["key with space"], "some value")


if __name__ == "__main__":
    unittest.main()