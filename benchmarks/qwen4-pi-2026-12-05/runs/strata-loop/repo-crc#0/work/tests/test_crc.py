import os
import random
import unittest

from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit


class TestCrc(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)

    def test_check_ccitt_false(self):
        self.assertEqual(crc16_ccitt_false(b"123456789"), 0x29B1)

    def test_check_xmodem(self):
        self.assertEqual(crc16_xmodem(b"123456789"), 0x31C3)

    def test_check_xmodem_empty(self):
        self.assertEqual(crc16_xmodem(b""), 0x0000)

    def test_check_kermit(self):
        self.assertEqual(crc16_kermit(b"123456789"), 0x2189)

    def test_check_kermit_empty(self):
        self.assertEqual(crc16_kermit(b""), 0x0000)

    def test_results_are_16bit(self):
        rng = random.Random(42)
        data = bytes(rng.randrange(256) for _ in range(64))
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            r = fn(data)
            self.assertIsInstance(r, int)
            self.assertTrue(0 <= r <= 0xFFFF)

    def test_chainable(self):
        rng = random.Random(7)
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            for _ in range(20):
                a = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 32)))
                b = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 32)))
                self.assertEqual(fn(b, fn(a)), fn(a + b))


if __name__ == "__main__":
    unittest.main()