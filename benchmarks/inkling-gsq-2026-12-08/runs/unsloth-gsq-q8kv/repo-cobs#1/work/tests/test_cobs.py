import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)


if __name__ == "__main__":
    unittest.main()


class TestCobsLongRun(unittest.TestCase):
    def test_long_run_no_zeros(self):
        data = b"x" * 300
        self.assertEqual(decode(encode(data)), data)

    def test_full_block_followed_by_zero(self):
        data = b"x" * 254 + b"\x00" + b"y"
        self.assertEqual(decode(encode(data)), data)

    def test_empty_block_marks_consecutive_zeros(self):
        data = b"a\x00\x00b\x00\x00\x00"
        self.assertEqual(decode(encode(data)), data)

    def test_trailing_zeros(self):
        for n in (1, 2, 10):
            data = b"a" + b"\x00" * n
            self.assertEqual(decode(encode(data)), data)

    def test_decode_rejects_zero_inside_block(self):
        with self.assertRaises(ValueError):
            decode(b"\x03\x01\x00\x02")

    def test_decode_rejects_code_past_end(self):
        with self.assertRaises(ValueError):
            decode(b"\x05\x01\x02")

    def test_decode_rejects_zero_code(self):
        with self.assertRaises(ValueError):
            decode(b"\x00")

    def test_random_roundtrips(self):
        import random
        rng = random.Random(1234)
        for _ in range(100):
            data = bytes(rng.randint(0, 255) for _ in range(rng.randint(0, 600)))
            self.assertEqual(decode(encode(data)), data)
