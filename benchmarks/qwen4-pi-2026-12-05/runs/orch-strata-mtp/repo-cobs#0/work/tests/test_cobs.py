import random
import unittest

from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_encode_vectors(self):
        vectors = [
            (b"", b"\x01"),
            (b"\x00", b"\x01\x01"),
            (b"\x00\x00", b"\x01\x01\x01"),
            (b"\x11\x22\x00\x33", b"\x03\x11\x22\x02\x33"),
            (bytes(range(1, 255)), b"\xff" + bytes(range(1, 255))),
            (bytes(range(0, 255)), b"\x01\xff" + bytes(range(1, 255))),
            (bytes(range(1, 256)), b"\xff" + bytes(range(1, 255)) + b"\x02\xff"),
            (bytes(range(2, 256)) + b"\x00", b"\xff" + bytes(range(2, 256)) + b"\x01\x01"),
            (
                bytes(range(3, 256)) + b"\x00\x01",
                b"\xfe" + bytes(range(3, 256)) + b"\x02\x01",
            ),
        ]
        for data, expected in vectors:
            with self.subTest(data=data[:8], length=len(data)):
                self.assertEqual(encode(data), expected)

    def test_decode_vectors(self):
        vectors = [
            (b"", b""),
            (b"\x01", b""),
            (b"\x01\x01", b"\x00"),
            (b"\x01\x01\x01", b"\x00\x00"),
            (b"\x03\x11\x22\x02\x33", b"\x11\x22\x00\x33"),
            (b"\xff" + bytes(range(1, 255)), bytes(range(1, 255))),
            (b"\x01\xff" + bytes(range(1, 255)), bytes(range(0, 255))),
            (b"\xff" + bytes(range(1, 255)) + b"\x02\xff", bytes(range(1, 256))),
            (b"\xff" + bytes(range(2, 256)) + b"\x01\x01", bytes(range(2, 256)) + b"\x00"),
            (b"\xfe" + bytes(range(3, 256)) + b"\x02\x01", bytes(range(3, 256)) + b"\x00\x01"),
        ]
        for data, expected in vectors:
            with self.subTest(data=data[:8], length=len(data)):
                self.assertEqual(decode(data), expected)

    def test_random_roundtrip(self):
        rng = random.Random(12345)
        for length in range(0, 1001):
            for density in (0.0, 0.01, 0.1, 0.5, 0.9):
                data = bytes(0 if rng.random() < density else rng.randrange(1, 256)
                             for _ in range(length))
                self.assertEqual(decode(encode(data)), data)

    def test_nonzero_roundtrip(self):
        rng = random.Random(6789)
        data = bytes(rng.randrange(1, 256) for _ in range(300))
        self.assertEqual(decode(encode(data)), data)

    def test_decode_errors(self):
        for bad in (b"\x03\x11\x00", b"\x00", b"\x05\x11\x22", b"\x02\x11\x00\x01"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    decode(bad)


if __name__ == "__main__":
    unittest.main()
