import unittest
from cfg import parse


class TestCfg(unittest.TestCase):
    def test_basic(self):
        d = parse("a = 1\n[uart]\nbaud = 9600\n")
        self.assertEqual(d[""]["a"], "1")
        self.assertEqual(d["uart"]["baud"], "9600")

    def test_keys_before_section(self):
        d = parse("top = yes\n[s]\nk = v\n")
        self.assertEqual(d[""], {"top": "yes"})

    def test_inline_comments_stripped(self):
        d = parse("[uart]\nbaud = 115200 ; default\nmode = uart # primary\n")
        self.assertEqual(d["uart"]["baud"], "115200")
        self.assertEqual(d["uart"]["mode"], "uart")

    def test_hash_without_leading_whitespace_is_value(self):
        d = parse("[s]\ntag = #fff\n")
        self.assertEqual(d["s"]["tag"], "#fff")

    def test_full_line_comments(self):
        d = parse("; a comment\n# another\n[s]\nk = v\n")
        self.assertEqual(d["s"], {"k": "v"})

    def test_quoted_value(self):
        d = parse('[s]\nname = "a ; b # c"\n')
        self.assertEqual(d["s"]["name"], "a ; b # c")

    def test_quoted_value_with_trailing_comment(self):
        d = parse('[s]\nname = "a ; b" ; real comment\n')
        self.assertEqual(d["s"]["name"], "a ; b")

    def test_quoted_escapes(self):
        d = parse('[s]\na = "say \\"hi\\""\nb = "c:\\\\path"\n')
        self.assertEqual(d["s"]["a"], 'say "hi"')
        self.assertEqual(d["s"]["b"], "c:\\path")

    def test_line_continuation(self):
        d = parse('[s]\nlong = one \\\n    two \\\n   three\n')
        self.assertEqual(d["s"]["long"], "one two three")

    def test_continuation_in_top_section(self):
        d = parse("a = x\\\ny\n")
        self.assertEqual(d[""]["a"], "xy")

    def test_bad_line_raises_with_line_number(self):
        with self.assertRaises(ValueError) as cm:
            parse("[s]\nk = v\nnot a valid line\n")
        self.assertIn("line 3", str(cm.exception))

    def test_bad_line_before_any_section(self):
        with self.assertRaises(ValueError) as cm:
            parse("oops\n")
        self.assertIn("line 1", str(cm.exception))

    def test_repeated_key_keeps_last(self):
        d = parse("[s]\nk = first\nk = second\n")
        self.assertEqual(d["s"]["k"], "second")

    def test_whitespace_stripped(self):
        d = parse("[s]\n  key  =   value  \n")
        self.assertEqual(d["s"]["key"], "value")


if __name__ == "__main__":
    unittest.main()