import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_long_run_no_zeros(self):
        # 300-byte sensor dump with no zeros: must not crash.
        data = bytes(range(1, 255)) * 2
        data = data[:300]
        enc = encode(data)
        self.assertEqual(decode(enc), data)

    def test_exactly_254_and_255_run(self):
        for length in (254, 255, 508):
            data = b"\x01" * length
            enc = encode(data)
            self.assertNotIn(0, enc)
            self.assertEqual(decode(enc), data)

    def test_all_zero_bytes(self):
        data = b"\x00" * 10
        self.assertEqual(decode(encode(data)), data)

    def test_decode_no_zeros_in_output(self):
        # Encoded frame must never contain a zero byte.
        for data in (b"\x01\x00\x02", b"\x02" * 300, b""):
            self.assertNotIn(0, encode(data))

    def test_malformed_zero_inside(self):
        with self.assertRaises(ValueError):
            decode(b"\x03\x11\x22\x02\x00\x33")

    def test_malformed_code_past_end(self):
        with self.assertRaises(ValueError):
            decode(b"\x05\x11\x22")
        with self.assertRaises(ValueError):
            decode(b"\x04\x11")
        # Valid: b"\x02\x11" encodes b"\x11".
        self.assertEqual(decode(b"\x02\x11"), b"\x11")

    def test_random_roundtrip(self):
        import random
        rng = random.Random(42)
        for _ in range(200):
            data = bytes(rng.choice((0, rng.randrange(1, 256)))
                        for _ in range(rng.randrange(0, 400)))
            self.assertEqual(decode(encode(data)), data)


if __name__ == "__main__":
    unittest.main()