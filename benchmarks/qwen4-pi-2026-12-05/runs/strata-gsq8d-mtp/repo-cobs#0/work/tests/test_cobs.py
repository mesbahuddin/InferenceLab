import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_long_run(self):
        # 300-byte dump with no zeros must not crash
        data = bytes(range(1, 255)) + b"\xaa" * 46
        enc = encode(data)
        self.assertEqual(decode(enc), data)

    def test_exact_254_run(self):
        data = b"\x01" * 254
        self.assertEqual(decode(encode(data)), data)
        self.assertIn(b"\xff", encode(data))

    def test_no_delimiter_in_output(self):
        self.assertNotIn(0, encode(b"a\x00\x00b" * 50))

    def test_malformed_zero_byte(self):
        with self.assertRaises(ValueError):
            decode(b"\x03\x11\x00\x33")

    def test_malformed_code_past_end(self):
        with self.assertRaises(ValueError):
            decode(b"\x05\x01")
        with self.assertRaises(ValueError):
            decode(b"\x04\x11")


if __name__ == "__main__":
    unittest.main()
