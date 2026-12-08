import random
import unittest

from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_long_run_of_nonzero(self):
        # 300-byte frame with no zeros: previously crashed.
        x = bytes((i % 255) + 1 for i in range(300))
        self.assertEqual(len(x), 300)
        enc = encode(x)
        self.assertEqual(decode(enc), x)
        # The 300 non-zero bytes are split into a 254-byte block + remainder.
        self.assertIn(b"\xff", enc)

    def test_255_and_508_byte_runs(self):
        for length in (254, 255, 508, 509):
            x = b"\x41" * length
            self.assertEqual(decode(encode(x)), x)

    def test_zeros_at_block_boundaries(self):
        x = b"\x00" + b"\x42" * 254 + b"\x00" + b"\x42" * 254 + b"\x00"
        self.assertEqual(decode(encode(x)), x)

    def test_never_encodes_zero(self):
        for length in range(0, 600):
            x = bytes([length % 251 or 1]) * length
            self.assertNotIn(0, encode(x))

    def test_decode_zero_inside(self):
        with self.assertRaises(ValueError):
            decode(b"\x03\x00\x11")

    def test_decode_code_past_end(self):
        with self.assertRaises(ValueError):
            decode(b"\x05\x11\x22")  # code says 4 bytes, only 2 present
        with self.assertRaises(ValueError):
            decode(b"\xff\x11")

    def test_decode_empty(self):
        self.assertEqual(decode(b""), b"")
        self.assertEqual(decode(b"\x01"), b"")

    def test_roundtrip_random(self):
        rng = random.Random(1234)
        for _ in range(200):
            length = rng.randint(0, 700)
            x = bytes(rng.randrange(256) for _ in range(length))
            self.assertEqual(decode(encode(x)), x)
            self.assertNotIn(0, encode(x))


if __name__ == "__main__":
    unittest.main()