import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_standard_vectors(self):
        r1_fe = bytes(range(1, 0xFF))        # 01..FE (254 bytes)
        r1_ff = bytes(range(1, 0x100))       # 01..FF (255 bytes)
        r2_ff = bytes(range(2, 0x100))       # 02..FF (254 bytes)
        r3_ff_0 = bytes(range(3, 0x100)) + b"\x00"
        vectors = [
            (b"", b"\x01"),
            (b"\x00", b"\x01\x01"),
            (b"\x00\x00", b"\x01\x01\x01"),
            (b"\x00\x11\x00", b"\x01\x02\x11\x01"),
            (b"\x11\x22\x00\x33", b"\x03\x11\x22\x02\x33"),
            (b"\x11\x22\x33\x44", b"\x05\x11\x22\x33\x44"),
            (b"\x11\x00\x00\x00", b"\x02\x11\x01\x01\x01"),
            (r1_fe, b"\xff" + r1_fe),
            (b"\x00" + r1_fe, b"\x01\xff" + r1_fe),
            (r1_ff, b"\xff" + r1_fe + b"\x02\xff"),
            (r2_ff + b"\x00", b"\xff" + r2_ff + b"\x01\x01"),
            (r3_ff_0 + b"\x01", b"\xfe" + bytes(range(3, 0x100)) + b"\x02\x01"),
        ]
        for raw, enc in vectors:
            self.assertEqual(encode(raw), enc, raw.hex())
            self.assertEqual(decode(enc), raw, enc.hex())

    def test_long_nonzero_runs(self):
        for n in (253, 254, 255, 300, 508, 509, 1000):
            x = bytes((i % 255) + 1 for i in range(n))
            e = encode(x)
            self.assertNotIn(0, e)
            self.assertEqual(decode(e), x)

    def test_roundtrip_random(self):
        import random
        rng = random.Random(1234)
        for _ in range(2000):
            n = rng.randrange(0, 800)
            zp = rng.random()
            x = bytes(0 if rng.random() < zp * 0.2 else rng.randrange(1, 256)
                      for _ in range(n))
            e = encode(x)
            self.assertNotIn(0, e)
            self.assertLessEqual(len(e), n + 1 + n // 254)
            self.assertEqual(decode(e), x)

    def test_malformed(self):
        for bad in (b"\x00", b"\x02\x00", b"\x03\x11\x00", b"\x05\x11\x22",
                    b"\x02", b"\x02\x11\x00\x01", b"\xff" + b"\x01" * 253):
            with self.assertRaises(ValueError, msg=bad.hex()):
                decode(bad)


if __name__ == "__main__":
    unittest.main()
