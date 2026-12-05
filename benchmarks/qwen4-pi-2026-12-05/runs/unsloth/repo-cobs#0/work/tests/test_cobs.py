import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_long_nonzero_run(self):
        x = bytes(range(1, 255)) * 2  # 508 non-zero bytes, no zeros
        enc = encode(x)
        self.assertEqual(decode(enc), x)
        # Every byte in the encoded frame must be non-zero (no delimiter inside).
        self.assertNotIn(0, enc)

    def test_roundtrip_lengths(self):
        import random
        rng = random.Random(42)
        for length in (0, 1, 253, 254, 255, 508, 1000):
            x = bytes(rng.randrange(0, 256) for _ in range(length))
            self.assertEqual(decode(encode(x)), x)

    def test_all_zero_bytes(self):
        x = b"\x00" * 50
        self.assertEqual(decode(encode(x)), x)

    def test_encode_no_zeros_inside(self):
        self.assertNotIn(0, encode(b"abc\x00def"))

    def test_decode_zero_byte_raises(self):
        with self.assertRaises(ValueError):
            decode(b"\x03abc\x00\x02de")

    def test_decode_code_past_end_raises(self):
        with self.assertRaises(ValueError):
            decode(b"\x05abc")  # claims 4 more bytes, only 3 present

    def test_decode_empty(self):
        self.assertEqual(decode(b""), b"")


if __name__ == "__main__":
    unittest.main()
