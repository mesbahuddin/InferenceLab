import unittest
from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")

    def test_keys_before_any_section(self):
        d = parse("top = yes\n[s]\nk = v\n")
        self.assertEqual(d[""]["top"], "yes")

    def test_inline_comments(self):
        d = parse("[uart]\nbaud = 115200 ; default\nport = /dev/tty0 # usb\n")
        self.assertEqual(d["uart"]["baud"], "115200")
        self.assertEqual(d["uart"]["port"], "/dev/tty0")

    def test_inline_hash_not_after_whitespace_kept(self):
        d = parse("k = a#b\n")
        self.assertEqual(d[""]["k"], "a#b")

    def test_whole_line_comments(self):
        d = parse("; comment\n# comment\nk = v\n")
        self.assertEqual(d[""]["k"], "v")
        self.assertEqual(len(d), 1)

    def test_quoted_value_keeps_comment_chars(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_value_with_trailing_comment(self):
        d = parse('name = "a ; b" ; real comment\n')
        self.assertEqual(d[""]["name"], "a ; b")

    def test_quoted_escapes(self):
        d = parse('p = "say \\"hi\\" and C:\\\\dir"\n')
        self.assertEqual(d[""]["p"], 'say "hi" and C:\\dir')

    def test_continuation_line(self):
        d = parse("path = part1 \\\n    part2 \\\n    part3\n")
        self.assertEqual(d[""]["path"], "part1 part2 part3")

    def test_continuation_then_comment(self):
        d = parse("path = a \\\n  b ; note\n")
        self.assertEqual(d[""]["path"], "a b")

    def test_invalid_line_raises_with_line_number(self):
        with self.assertRaises(ValueError) as cm:
            parse("ok = 1\n[uart]\ngarbage line\n")
        self.assertIn("line 3", str(cm.exception))

    def test_invalid_line_number_first(self):
        with self.assertRaises(ValueError) as cm:
            parse("bad here\n")
        self.assertIn("line 1", str(cm.exception))

    def test_repeated_key_keeps_last(self):
        d = parse("k = 1\nk = 2\n")
        self.assertEqual(d[""]["k"], "2")

    def test_strip_whitespace(self):
        d = parse("  key   =   spaced value  \n")
        self.assertEqual(d[""]["key"], "spaced value")


if __name__ == "__main__":
    unittest.main()