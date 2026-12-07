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
            (b"\x11\x22\x00\x33", b"\x03\x11\x22\x02\x33"),
            (bytes(range(1, 255)), b"\xff" + bytes(range(1, 255))),
            (b"\x00" + bytes(range(1, 255)), b"\x01\xff" + bytes(range(1, 255))),
            (
                bytes(range(1, 256)),
                b"\xff" + bytes(range(1, 255)) + b"\x02\xff",
            ),
            (
                bytes(range(2, 256)) + b"\x00",
                b"\xff" + bytes(range(2, 256)) + b"\x01\x01",
            ),
            (
                bytes(range(3, 256)) + b"\x00\x01",
                b"\xfe" + bytes(range(3, 256)) + b"\x02\x01",
            ),
        ]
        for src, expected in vectors:
            with self.subTest(src=src[:8]):
                self.assertEqual(encode(src), expected)
                self.assertEqual(decode(expected), src)

    def test_decode_errors(self):
        for bad in (b"", b"\x00", b"\x03\x11\x00", b"\x05\x11\x22", b"\x02\x11\x00\x01"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    decode(bad)

    def test_long_nonzero_run(self):
        x = bytes((i % 255) + 1 for i in range(300))
        enc = encode(x)
        self.assertEqual(len(enc), 302)
        self.assertNotIn(0, enc)
        self.assertEqual(decode(enc), x)

    def test_randomized_roundtrip(self):
        rng = random.Random(12345)
        for trial in range(3000):
            length = rng.randrange(0, 1001)
            kind = trial % 3
            if kind == 0:
                # biased toward zeros
                x = bytes(rng.choice((0, 0, 0, rng.randrange(1, 256))) for _ in range(length))
            elif kind == 1:
                # no zeros at all
                x = bytes(rng.randrange(1, 256) for _ in range(length))
            else:
                x = bytes(rng.randrange(256) for _ in range(length))
            enc = encode(x)
            self.assertNotIn(0, enc, msg=f"zero byte in encoded output for trial {trial}")
            self.assertEqual(decode(enc), x, msg=f"roundtrip failed for trial {trial}")


if __name__ == "__main__":
    unittest.main()