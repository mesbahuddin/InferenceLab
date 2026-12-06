import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_roundtrip_long_runs(self):
        for length in (253, 254, 255, 300, 508, 509, 1000):
            x = b"\x01" * length
            encoded = encode(x)
            self.assertNotIn(0, encoded)
            self.assertEqual(decode(encoded), x)

    def test_roundtrip_long_with_zeros(self):
        x = b"\x02" * 300 + b"\x00" + b"\x03" * 300
        self.assertEqual(decode(encode(x)), x)

    def test_encode_splits_long_blocks(self):
        # A 254-byte run is one block; 255 must split.
        self.assertEqual(encode(b"\x01" * 255),
                         b"\xff" + b"\x01" * 254 + b"\x02\x01")

    def test_decode_zero_inside_data(self):
        with self.assertRaises(ValueError):
            decode(b"\x03\x11\x00\x33")

    def test_decode_code_past_end(self):
        with self.assertRaises(ValueError):
            decode(b"\x05\x11\x22")

    def test_decode_empty_frame_ok(self):
        # b"\x01" is an empty payload with an implied final delimiter.
        self.assertEqual(decode(b"\x01"), b"")

    def test_roundtrip_random(self):
        import random
        rng = random.Random(42)
        for _ in range(200):
            x = bytes(rng.randrange(256) for _ in range(rng.randrange(600)))
            self.assertEqual(decode(encode(x)), x)


if __name__ == "__main__":
    unittest.main()
