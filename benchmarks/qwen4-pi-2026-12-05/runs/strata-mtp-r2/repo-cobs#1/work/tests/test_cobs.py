import os
import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_long_nonzero_run(self):
        x = b"\xAB" * 300
        enc = encode(x)
        # 300 bytes needs at least two blocks (max 254 per block)
        self.assertEqual(decode(enc), x)
        self.assertTrue(all(b != 0 for b in enc))

    def test_long_run_with_zeros(self):
        x = b"\xAB" * 254 + b"\x00" + b"\xCD" * 253
        self.assertEqual(decode(encode(x)), x)

    def test_zero_byte_in_data_rejected(self):
        with self.assertRaises(ValueError):
            decode(b"\x02\x11\x00\x33")

    def test_code_past_end_rejected(self):
        with self.assertRaises(ValueError):
            decode(b"\x05\x11\x22")

    def test_roundtrip_random(self):
        rng = __import__("random").Random(42)
        for _ in range(200):
            n = rng.randrange(0, 600)
            x = bytes(rng.randrange(0, 256) for _ in range(n))
            self.assertEqual(decode(encode(x)), x)

    def test_roundtrip_all_byte_values(self):
        x = bytes(range(256))
        self.assertEqual(decode(encode(x)), x)


if __name__ == "__main__":
    unittest.main()