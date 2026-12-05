import unittest
from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")

    def test_inline_comments(self):
        d = parse("baud = 115200 ; default\nport = 1 # main\nx = v\n")
        self.assertEqual(d[""]["baud"], "115200")
        self.assertEqual(d[""]["port"], "1")
        self.assertEqual(d[""]["x"], "v")

    def test_comment_lines(self):
        d = parse("; whole line\n# another\na = 1\n")
        self.assertEqual(d, {"": {"a": "1"}})

    def test_quoted_value(self):
        d = parse('name = "a ; b # c"\nother = "x" # comment\n')
        self.assertEqual(d[""]["name"], "a ; b # c")
        self.assertEqual(d[""]["other"], "x")

    def test_quoted_escapes(self):
        d = parse('q = "say \\"hi\\""\nb = "c:\\\\path"\n')
        self.assertEqual(d[""]["q"], 'say "hi"')
        self.assertEqual(d[""]["b"], "c:\\path")

    def test_continuation(self):
        d = parse("path = a;\\\n   b\n")
        self.assertEqual(d[""]["path"], "a;b")

    def test_bad_line(self):
        with self.assertRaises(ValueError) as cm:
            parse("ok = 1\nbad line here\n")
        self.assertIn("line 2", str(cm.exception))

    def test_repeated_key(self):
        d = parse("k = 1\nk = 2\n")
        self.assertEqual(d[""], {"k": "2"})


if __name__ == "__main__":
    unittest.main()
