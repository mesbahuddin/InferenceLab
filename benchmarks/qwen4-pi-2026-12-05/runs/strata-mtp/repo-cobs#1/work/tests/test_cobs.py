import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_long_nonzero_run(self):
        # 300-byte dump with no zeros: must split into 254-byte blocks.
        x = bytes(range(1, 255)) * 2
        x = x[:300]
        enc = encode(x)
        self.assertNotIn(0, enc)
        self.assertEqual(decode(enc), x)

    def test_254_and_255_boundaries(self):
        for length in (253, 254, 255, 508, 509):
            x = b"\x01" * length
            self.assertEqual(decode(encode(x)), x)

    def test_many_zeros(self):
        for length in (1, 2, 300):
            x = b"\x00" * length
            self.assertEqual(decode(encode(x)), x)

    def test_mixed(self):
        x = (b"A" * 10 + b"\x00") * 40
        self.assertEqual(decode(encode(x)), x)

    def test_zero_in_data(self):
        with self.assertRaises(ValueError):
            decode(b"\x03\x11\x22\x00")

    def test_code_past_end(self):
        with self.assertRaises(ValueError):
            decode(b"\x05\x11\x22")

    def test_trailing_incomplete_block(self):
        # code 3 promises 2 data bytes but only 1 is present
        with self.assertRaises(ValueError):
            decode(b"\x03\x11")

    def test_roundtrip_random(self):
        import random
        rng = random.Random(42)
        for _ in range(200):
            x = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 800)))
            self.assertEqual(decode(encode(x)), x)


if __name__ == "__main__":
    unittest.main()
