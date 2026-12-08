import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_long_run_nonzero(self):
        data = bytes(range(1, 255)) * 2  # 508 non-zero bytes, no zeros
        enc = encode(data)
        self.assertEqual(decode(enc), data)
        # 508 bytes of non-zero data must be split at 254-byte boundaries
        self.assertNotIn(0, enc)
        self.assertEqual(enc[:255], b"\xff" + bytes(range(1, 255)))

    def test_exactly_254(self):
        data = b"\x01" * 254
        self.assertEqual(encode(data), b"\xff" + data)
        self.assertEqual(decode(encode(data)), data)

    def test_exactly_255(self):
        data = b"\x01" * 255
        enc = encode(data)
        self.assertEqual(enc[:255], b"\xff" + data[:254])
        self.assertEqual(decode(enc), data)

    def test_long_zeros(self):
        data = b"\x00" * 1000
        self.assertEqual(decode(encode(data)), data)

    def test_roundtrip_long(self):
        import random
        random.seed(42)
        for _ in range(50):
            n = random.randint(0, 2000)
            x = bytes(random.choice([0, random.randint(1, 255)]) for _ in range(n))
            self.assertEqual(decode(encode(x)), x)

    def test_decode_zero_byte_raises(self):
        with self.assertRaises(ValueError):
            decode(b"\x02\x11\x00\x33")

    def test_decode_code_past_end_raises(self):
        with self.assertRaises(ValueError):
            decode(b"\x05\x11\x22")  # claims 4 data bytes, only 2 present
        with self.assertRaises(ValueError):
            decode(b"\xff\x11")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)


if __name__ == "__main__":
    unittest.main()
