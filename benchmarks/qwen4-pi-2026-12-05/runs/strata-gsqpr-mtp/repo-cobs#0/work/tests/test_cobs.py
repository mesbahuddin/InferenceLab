import unittest

from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_long_run_no_zeros(self):
        # 300 non-zero bytes: must not crash and must round-trip.
        x = bytes(range(1, 255)) * 2  # 508 non-zero bytes
        self.assertEqual(decode(encode(x)), x)
        # A run exactly at the 254 boundary.
        for n in (253, 254, 255, 508, 509):
            x = b"\x01" * n
            self.assertEqual(decode(encode(x)), x)

    def test_long_run_with_zeros(self):
        x = b"\x01" * 300 + b"\x00" + b"\x02" * 254 + b"\x00" + b"\x03"
        self.assertEqual(decode(encode(x)), x)

    def test_no_zero_bytes_in_encoded_output(self):
        for x in (b"\x01" * 300, b"a\x00b\x00c", b"\x00" * 10):
            self.assertNotIn(0, encode(x))

    def test_decode_rejects_zero_byte(self):
        with self.assertRaises(ValueError):
            decode(b"\x02\x00\x01")  # zero inside the payload
        with self.assertRaises(ValueError):
            decode(b"\x00")

    def test_decode_rejects_code_past_end(self):
        with self.assertRaises(ValueError):
            decode(b"\x05\x01")  # code 5 but only one byte follows
        with self.assertRaises(ValueError):
            decode(b"\xFF\x01")  # code 255 but only one byte follows

    def test_roundtrip_random(self):
        import random

        rng = random.Random(1234)
        for _ in range(200):
            n = rng.randint(0, 600)
            x = bytes(rng.randint(0, 255) for _ in range(n))
            self.assertEqual(decode(encode(x)), x)


if __name__ == "__main__":
    unittest.main()