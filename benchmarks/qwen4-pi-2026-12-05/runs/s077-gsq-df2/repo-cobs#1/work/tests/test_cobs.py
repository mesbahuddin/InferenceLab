import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_long_nonzero_run(self):
        """Encode/decode 300 non-zero bytes (the original crash case)."""
        data = bytes(range(1, 255)) + bytes(range(1, 46))  # 300 bytes, no zeros
        encoded = encode(data)
        self.assertEqual(decode(encoded), data)

    def test_exactly_254_nonzero(self):
        """Boundary: exactly 254 non-zero bytes (one full block)."""
        data = bytes(range(1, 255))  # 254 bytes
        encoded = encode(data)
        self.assertEqual(decode(encoded), data)

    def test_255_nonzero(self):
        """Boundary: 255 non-zero bytes (one block + one byte)."""
        data = bytes(range(1, 255)) + b"\x01"  # 255 bytes
        encoded = encode(data)
        self.assertEqual(decode(encoded), data)

    def test_all_zeros(self):
        """Frame consisting entirely of zero bytes."""
        data = b"\x00" * 10
        self.assertEqual(decode(encode(data)), data)

    def test_decode_rejects_zero_byte(self):
        """Malformed: a zero byte inside the data."""
        with self.assertRaises(ValueError):
            decode(b"\x03\x00\x11\x22")

    def test_decode_rejects_code_past_end(self):
        """Malformed: code byte claims more data than available."""
        with self.assertRaises(ValueError):
            decode(b"\x05\x11\x22")  # code=5 but only 2 bytes follow

    def test_decode_empty(self):
        """Empty input decodes to empty output."""
        self.assertEqual(decode(b""), b"")

    def test_roundtrip_random(self):
        """Roundtrip with various pseudo-random patterns."""
        import random
        rng = random.Random(42)
        for _ in range(50):
            length = rng.randint(0, 600)
            data = bytes(rng.randint(0, 255) for _ in range(length))
            self.assertEqual(decode(encode(data)), data)


if __name__ == "__main__":
    unittest.main()
