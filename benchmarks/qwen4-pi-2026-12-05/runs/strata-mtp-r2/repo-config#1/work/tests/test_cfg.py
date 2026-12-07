import unittest
from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")

    def test_inline_comment(self):
        d = parse("baud = 115200 ; default\nmode = fast # ok\n")
        self.assertEqual(d[""]["baud"], "115200")
        self.assertEqual(d[""]["mode"], "fast")

    def test_inline_comment_needs_whitespace_before(self):
        d = parse("url = http://x?a=1;b#2\n")
        self.assertEqual(d[""]["url"], "http://x?a=1;b#2")

    def test_full_line_comment(self):
        d = parse("; note\n# note\na = 1\n")
        self.assertEqual(d, {"": {"a": "1"}})

    def test_quoted_value(self):
        d = parse('name = "a ; b # c"\n')
        self.assertEqual(d[""]["name"], "a ; b # c")

    def test_quoted_value_with_trailing_comment(self):
        d = parse('name = "x" ; comment # other\n')
        self.assertEqual(d[""]["name"], "x")

    def test_quoted_escapes(self):
        d = parse(r'p = "say \"hi\" c:\\dir"' + "\n")
        self.assertEqual(d[""]["p"], 'say "hi" c:\\dir')

    def test_continuation(self):
        d = parse("msg = hello \\\n   world\n")
        self.assertEqual(d[""]["msg"], "hello world")

    def test_continuation_in_value_with_comment(self):
        d = parse("a = one \\\n  two ; trailing\n")
        self.assertEqual(d[""]["a"], "one two")

    def test_bad_line_raises(self):
        with self.assertRaises(ValueError) as cm:
            parse("a = 1\n\ngarbage line\nb = 2\n")
        self.assertIn("line 3", str(cm.exception))

    def test_bad_line_first(self):
        with self.assertRaises(ValueError) as cm:
            parse("oops\n")
        self.assertIn("line 1", str(cm.exception))

    def test_repeated_key_keeps_last(self):
        d = parse("a = 1\n[s]\na = 2\nb = 1\nb = 2\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["s"]["a"], "2")
        self.assertEqual(d["s"]["b"], "2")


if __name__ == "__main__":
    unittest.main()
