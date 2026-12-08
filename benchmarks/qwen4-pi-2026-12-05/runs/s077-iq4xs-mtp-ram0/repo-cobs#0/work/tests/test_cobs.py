import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_no_zeros_long_run(self):
        # Regression: encode() used to crash / corrupt long runs of
        # non-zero bytes because code bytes cannot exceed 0xFF.
        data = bytes(range(1, 256)) * 2  # 510 bytes, no zeros
        enc = encode(data)
        self.assertNotIn(0, enc)
        self.assertEqual(decode(enc), data)

    def test_exact_block_boundary(self):
        data = b"\x11" * 254
        enc = encode(data)
        self.assertEqual(enc, b"\xff" + b"\x11" * 254)
        self.assertEqual(decode(enc), data)

    def test_malformed_zero_inside(self):
        with self.assertRaises(ValueError):
            decode(b"\x02\x00\x01")

    def test_malformed_code_past_end(self):
        with self.assertRaises(ValueError):
            decode(b"\x05\x11\x22")  # claims 4 bytes, only 2 present
        with self.assertRaises(ValueError):
            decode(b"\xff\x11")  # claims 254 bytes, only 1 present


if __name__ == "__main__":
    unittest.main()
