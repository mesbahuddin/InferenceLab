import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_long_run_of_nonzero(self):
        x = bytes(range(1, 255)) * 2  # 508 non-zero bytes, no zeros
        self.assertEqual(decode(encode(x)), x)

    def test_254_byte_run_uses_ff_code(self):
        x = b"\x01" * 254
        enc = encode(x)
        self.assertEqual(enc[0], 0xFF)
        # 0xFF block of 254 bytes, then an empty trailing block (code 0x01)
        self.assertEqual(enc[1:], b"\x01" * 254 + b"\x01")
        self.assertEqual(decode(enc), x)

    def test_255_byte_run_is_split(self):
        x = b"\x01" * 255
        enc = encode(x)
        self.assertEqual(enc[:255], b"\xff" + b"\x01" * 254)
        self.assertEqual(enc[255:], b"\x02\x01")
        self.assertEqual(decode(enc), x)

    def test_zeros_around_long_runs(self):
        x = b"\x00" + b"\x02" * 500 + b"\x00" * 3
        self.assertEqual(decode(encode(x)), x)

    def test_no_zero_bytes_in_encoded_output(self):
        for x in (b"", b"\x00" * 5, b"\x01" * 600, bytes(range(256)) * 3):
            self.assertNotIn(0, encode(x))

    def test_decode_rejects_zero_byte(self):
        with self.assertRaises(ValueError):
            decode(b"\x03\x11\x00\x02\x33")

    def test_decode_rejects_code_past_end(self):
        with self.assertRaises(ValueError):
            decode(b"\x05\x11\x22")  # code 5 but only 2 data bytes follow
        with self.assertRaises(ValueError):
            decode(b"\xff\x01")

    def test_roundtrip_random(self):
        import random
        random.seed(1234)
        for _ in range(200):
            x = bytes(random.randint(0, 255) for _ in range(random.randint(0, 800)))
            self.assertEqual(decode(encode(x)), x)


if __name__ == "__main__":
    unittest.main()
