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


class TestCobsFixed(unittest.TestCase):
    def test_long_run_of_nonzero_bytes(self):
        # 300-byte sensor dump with no zeros
        x = bytes(range(1, 100)) * 4  # 396 bytes, no zero bytes
        enc = encode(x)
        self.assertNotIn(0x00, enc)
        self.assertEqual(decode(enc), x)

    def test_roundtrip_various(self):
        cases = [
            b"",
            b"\x00",
            b"\x00\x00",
            b"abc",
            b"abc\x00",
            b"abc\x00def\x00",
            bytes([0x01]) * 254,
            bytes([0x01]) * 255,
            bytes([0x02]) * 254 + b"\x00" + bytes([0x03]) * 10,
            b"\x01\x00\x02\x01\x00\x03\x00",
        ]
        for x in cases:
            self.assertEqual(decode(encode(x)), x)

    def test_decode_zero_byte_in_frame(self):
        self.assertRaises(ValueError, decode, b"\x03\x11\x00\x22")
        self.assertRaises(ValueError, decode, b"\x01\x00")

    def test_decode_code_points_past_end(self):
        self.assertRaises(ValueError, decode, b"\x05\x11\x22")
        self.assertRaises(ValueError, decode, b"\xFF\x11")

    def test_no_extra_trailing_block_at_block_boundary(self):
        x = bytes([0x07]) * 254
        self.assertEqual(encode(x), b"\xFF" + x)
