import random
import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_standard_vectors(self):
        vectors = [
            (b"", b"\x01"),
            (b"\x00", b"\x01\x01"),
            (b"\x00\x00", b"\x01\x01\x01"),
            (b"\x00\x11\x00", b"\x01\x02\x11\x01"),
            (b"\x11\x22\x00\x33", b"\x03\x11\x22\x02\x33"),
            (b"\x11\x22\x33\x44", b"\x05\x11\x22\x33\x44"),
            (b"\x11\x00\x00\x00", b"\x02\x11\x01\x01\x01"),
            (bytes(range(1, 0xFF)), b"\xFF" + bytes(range(1, 0xFF))),
            (b"\x00" + bytes(range(1, 0xFF)),
             b"\x01\xFF" + bytes(range(1, 0xFF))),
            (bytes(range(1, 0x100)), b"\xFF" + bytes(range(1, 0xFF)) + b"\x02\xFF"),
            (bytes(range(2, 0x100)) + b"\x00",
             b"\xFF" + bytes(range(2, 0x100)) + b"\x01\x01"),
            (bytes(range(3, 0x100)) + b"\x00\x01",
             b"\xFE" + bytes(range(3, 0x100)) + b"\x02\x01"),
        ]
        for data, expected in vectors:
            with self.subTest(data=data[:8]):
                self.assertEqual(encode(data), expected)
                self.assertEqual(decode(expected), data)
                self.assertNotIn(0, expected)

    def test_long_nonzero_run(self):
        data = bytes([0xAA]) * 300
        enc = encode(data)
        self.assertNotIn(0, enc)
        self.assertEqual(len(enc), len(data) + (len(data) + 253) // 254)
        self.assertEqual(decode(enc), data)
        self.assertEqual(decode(encode(data)), data)

    def test_fuzz_roundtrip(self):
        rng = random.Random(1234)
        for _ in range(500):
            n = rng.randrange(0, 1001)
            mode = rng.randrange(3)
            if mode == 0:  # zero-heavy
                data = bytes(rng.choice([0, 0, 0, rng.randrange(1, 256)])
                             for _ in range(n))
            elif mode == 1:  # zero-free
                data = bytes(rng.randrange(1, 256) for _ in range(n))
            else:  # runs
                data = bytearray()
                while len(data) < n:
                    byte = rng.choice([0, rng.randrange(256)])
                    run = rng.randrange(1, 300)
                    data.extend(bytes([byte]) * run)
                data = bytes(data[:n])
            enc = encode(data)
            self.assertNotIn(0, enc)
            self.assertEqual(decode(enc), data)

    def test_decode_rejects_zero_byte(self):
        with self.assertRaises(ValueError):
            decode(b"\x02\x11\x00\x33")
        with self.assertRaises(ValueError):
            decode(b"\x00")

    def test_decode_rejects_code_past_end(self):
        with self.assertRaises(ValueError):
            decode(b"\x05\x11\x22")
        with self.assertRaises(ValueError):
            decode(b"")


if __name__ == "__main__":
    unittest.main()