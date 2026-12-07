import random
import unittest

from crc import crc16_ccitt_false, crc16_kermit, crc16_xmodem

ALL = (crc16_ccitt_false, crc16_xmodem, crc16_kermit)


class TestCrc(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)

    def test_empty_init_values(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)
        self.assertEqual(crc16_xmodem(b""), 0x0000)
        self.assertEqual(crc16_kermit(b""), 0x0000)

    def test_check_values(self):
        data = b"123456789"
        self.assertEqual(crc16_ccitt_false(data), 0x29B1)
        self.assertEqual(crc16_xmodem(data), 0x31C3)
        self.assertEqual(crc16_kermit(data), 0x2189)

    def test_results_are_16_bit(self):
        rng = random.Random(1234)
        for f in ALL:
            for _ in range(20):
                n = rng.randrange(0, 64)
                data = bytes(rng.randrange(256) for _ in range(n))
                v = f(data)
                self.assertIsInstance(v, int)
                self.assertTrue(0 <= v <= 0xFFFF)

    def test_bytearray_and_memoryview(self):
        data = b"123456789"
        for f in ALL:
            expected = f(data)
            self.assertEqual(f(bytearray(data)), expected)
            self.assertEqual(f(memoryview(data)), expected)

    def test_chaining(self):
        rng = random.Random(42)
        pieces = {
            b"123456789": [
                [b"1", b"234", b"56", b"789"],
                [b"", b"1234567", b"", b"89", b""],
                [b"123456789", b""],
                [b"", b"123456789", b""],
            ],
            b"The quick brown fox jumps over the lazy dog": [
                [b"The quick brown fox", b" jumps over the lazy dog"],
                [b"", b"The quick brown fox jumps over the lazy dog", b""],
                [b"The", b" quick", b" brown", b" fox", b" jumps", b" over",
                 b" the", b" lazy", b" dog"],
            ],
        }
        # plus one longer random-ish buffer split at random points
        big = bytes(rng.randrange(256) for _ in range(500))
        splits = []
        for _ in range(5):
            cuts = sorted(rng.sample(range(1, 500), 6))
            parts, prev = [], 0
            for c in cuts + [500]:
                parts.append(big[prev:c])
                prev = c
                if rng.random() < 0.3:
                    parts.append(b"")
            splits.append(parts)
        pieces[big] = splits

        for f in ALL:
            for whole, ways in pieces.items():
                expected = f(whole)
                for way in ways:
                    joined = b"".join(way)
                    self.assertEqual(joined, whole)
                    crc = f(b"")
                    for piece in way:
                        crc = f(piece, crc)
                    self.assertEqual(crc, expected)


if __name__ == "__main__":
    unittest.main()