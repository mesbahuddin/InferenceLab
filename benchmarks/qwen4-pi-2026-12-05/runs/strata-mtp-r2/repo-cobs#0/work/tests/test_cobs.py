import random
import unittest

from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_no_zero_bytes_in_output(self):
        for x in (b"", b"\x00", b"\x00\x00", b"a\x00" * 50, bytes(range(1, 256)) * 3):
            self.assertNotIn(0, encode(x))

    def test_long_run_of_non_zero_bytes(self):
        # Regression: runs longer than 254 bytes used to overflow the code byte.
        for n in (254, 255, 300, 508, 509, 1000):
            data = bytes((i % 254) + 1 for i in range(n))
            frame = encode(data)
            self.assertNotIn(0, frame)
            self.assertEqual(decode(frame), data)
            self.assertLessEqual(len(frame), n + n // 254 + 1)

    def test_long_run_interleaved_with_zeros(self):
        for n in (254, 255, 300, 700):
            for tail in (b"", b"\x00", b"\x00abc"):
                data = b"\xff" * n + tail
                self.assertEqual(decode(encode(data)), data)

    def test_exact_vectors(self):
        self.assertEqual(encode(b""), b"")
        self.assertEqual(encode(b"\x00"), b"\x01\x01")
        self.assertEqual(encode(b"\xff" * 254), b"\xff" + b"\xff" * 254)

    def test_trailing_zero_is_preserved(self):
        for x in (b"abc\x00", b"\x00abc\x00", b"\xff" * 254 + b"\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_decode_empty_frame(self):
        self.assertEqual(decode(b""), b"")

    def test_decode_single_block(self):
        # code byte 0x04 == 3 data bytes
        self.assertEqual(decode(b"\x04\x11\x22\x33"), b"\x11\x22\x33")
        self.assertEqual(decode(encode(b"\x11\x22\x33\x44")), b"\x11\x22\x33\x44")

    def test_decode_rejects_zero_byte(self):
        with self.assertRaises(ValueError):
            decode(b"\x03\x11\x00\x33")
        with self.assertRaises(ValueError):
            decode(b"\x00")

    def test_decode_rejects_code_past_end(self):
        with self.assertRaises(ValueError):
            decode(b"\x05abc")
        with self.assertRaises(ValueError):
            decode(b"\xff\x01\x02")

    def test_random_roundtrip(self):
        rnd = random.Random(1234)
        for _ in range(2000):
            n = rnd.randint(0, 800)
            x = bytes(rnd.choice((0, 0, rnd.randrange(1, 256))) for _ in range(n))
            self.assertEqual(decode(encode(x)), x)


if __name__ == "__main__":
    unittest.main()