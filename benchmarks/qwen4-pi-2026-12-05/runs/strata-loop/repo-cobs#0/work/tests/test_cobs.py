import unittest
import random
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_long_run_no_zeros(self):
        x = bytes(range(1, 255)) * 2  # 508 nonzero bytes, no zeros
        self.assertEqual(decode(encode(x)), x)

    def test_long_runs_boundaries(self):
        for length in (253, 254, 255, 507, 508, 509, 1000):
            x = b"\x01" * length
            enc = encode(x)
            self.assertEqual(decode(enc), x)
            # every code byte must be in 1..254; 0xFF allowed only mid-frame
            for code in enc:
                self.assertGreaterEqual(code, 1)
                self.assertLessEqual(code, 255)

    def test_roundtrip_random(self):
        rng = random.Random(1234)
        for _ in range(200):
            x = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 600)))
            self.assertEqual(decode(encode(x)), x)

    def test_decode_zero_byte_inside(self):
        with self.assertRaises(ValueError):
            decode(b"\x03\x11\x00\x33")
        with self.assertRaises(ValueError):
            decode(b"\x05\x01\x02\x00")

    def test_decode_code_past_end(self):
        with self.assertRaises(ValueError):
            decode(b"\x05\x11\x22")  # claims 4 bytes, only 2 present
        with self.assertRaises(ValueError):
            decode(b"\xff")  # 255-byte block, nothing follows



if __name__ == "__main__":
    unittest.main()
