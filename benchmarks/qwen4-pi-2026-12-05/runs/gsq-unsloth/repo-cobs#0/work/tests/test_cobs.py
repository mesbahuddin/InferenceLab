import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_no_zero_bytes_in_encoding(self):
        x = bytes(range(1, 255))
        enc = encode(x)
        self.assertNotIn(0, enc)
        self.assertEqual(decode(enc), x)

    def test_long_run_of_nonzero(self):
        x = b"\x42" * 300
        enc = encode(x)
        self.assertEqual(decode(enc), x)
        # standard COBS splits at 254: FF + 254 bytes, then 47 bytes
        self.assertEqual(enc, b"\xff" + b"\x42" * 254 + b"\x2f" + b"\x42" * 46)

    def test_exactly_254(self):
        x = b"\x01" * 254
        self.assertEqual(decode(encode(x)), x)

    def test_255_nonzero(self):
        x = b"\x01" * 255
        self.assertEqual(decode(encode(x)), x)

    def test_many_zeros(self):
        x = bytes(10)
        self.assertEqual(decode(encode(x)), x)

    def test_zero_inside_data_raises(self):
        with self.assertRaises(ValueError):
            decode(b"\x03\x11\x22\x00")

    def test_code_past_end_raises(self):
        with self.assertRaises(ValueError):
            decode(b"\x03\x11")
        with self.assertRaises(ValueError):
            decode(b"\xff\x11")

    def test_empty_frame(self):
        self.assertEqual(decode(encode(b"")), b"")


if __name__ == "__main__":
    unittest.main()
