import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_long_run_of_nonzero_bytes(self):
        # 300-byte sensor dump with no zeros: exercises 0xFF code split
        x = bytes([1] * 300)
        enc = encode(x)
        self.assertNotIn(0, enc)
        self.assertEqual(decode(enc), x)

    def test_long_run_exact_boundaries(self):
        for n in (253, 254, 255, 256, 507, 508):
            x = b"\x02" * n
            self.assertEqual(decode(encode(x)), x)

    def test_long_run_with_zeros(self):
        x = b"\x03" * 600 + b"\x00" + b"\x01" * 300
        self.assertEqual(decode(encode(x)), x)

    def test_decode_zero_byte_raises(self):
        with self.assertRaises(ValueError):
            decode(b"\x03\x11\x00\x33")

    def test_decode_code_past_end_raises(self):
        with self.assertRaises(ValueError):
            decode(b"\x05\x11\x22")

    def test_decode_empty_raises(self):
        with self.assertRaises(ValueError):
            decode(b"")

    def test_all_zero_runs(self):
        x = b"\x00" * 300
        self.assertEqual(decode(encode(x)), x)


if __name__ == "__main__":
    unittest.main()
