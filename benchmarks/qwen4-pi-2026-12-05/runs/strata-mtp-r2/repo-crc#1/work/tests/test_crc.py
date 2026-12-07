import random
import unittest

from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit

CHECK = b"123456789"


class TestCrcCcittFalse(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)

    def test_check_value(self):
        self.assertEqual(crc16_ccitt_false(CHECK), 0x29B1)

    def test_result_is_16bit(self):
        self.assertTrue(0 <= crc16_ccitt_false(CHECK) <= 0xFFFF)

    def test_chainable(self):
        a, b = b"abc", b"123"
        self.assertEqual(
            crc16_ccitt_false(a + b),
            crc16_ccitt_false(b, crc16_ccitt_false(a)),
        )

    def test_chainable_random(self):
        rng = random.Random(0xC1)
        for _ in range(200):
            a = bytes(rng.getrandbits(8) for _ in range(rng.randint(0, 40)))
            b = bytes(rng.getrandbits(8) for _ in range(rng.randint(0, 40)))
            self.assertEqual(
                crc16_ccitt_false(a + b),
                crc16_ccitt_false(b, crc16_ccitt_false(a)),
            )


class TestCrcXmodem(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_xmodem(b""), 0x0000)

    def test_check_value(self):
        self.assertEqual(crc16_xmodem(CHECK), 0x31C3)

    def test_result_is_16bit(self):
        self.assertTrue(0 <= crc16_xmodem(CHECK) <= 0xFFFF)

    def test_chainable(self):
        a, b = b"abc", b"123"
        self.assertEqual(
            crc16_xmodem(a + b),
            crc16_xmodem(b, crc16_xmodem(a)),
        )

    def test_chainable_random(self):
        rng = random.Random(0x0)
        for _ in range(200):
            a = bytes(rng.getrandbits(8) for _ in range(rng.randint(0, 40)))
            b = bytes(rng.getrandbits(8) for _ in range(rng.randint(0, 40)))
            self.assertEqual(
                crc16_xmodem(a + b),
                crc16_xmodem(b, crc16_xmodem(a)),
            )


class TestCrcKermit(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_kermit(b""), 0x0000)

    def test_check_value(self):
        self.assertEqual(crc16_kermit(CHECK), 0x2189)

    def test_result_is_16bit(self):
        self.assertTrue(0 <= crc16_kermit(CHECK) <= 0xFFFF)

    def test_chainable(self):
        a, b = b"abc", b"123"
        self.assertEqual(
            crc16_kermit(a + b),
            crc16_kermit(b, crc16_kermit(a)),
        )

    def test_chainable_random(self):
        rng = random.Random(0x2189)
        for _ in range(200):
            a = bytes(rng.getrandbits(8) for _ in range(rng.randint(0, 40)))
            b = bytes(rng.getrandbits(8) for _ in range(rng.randint(0, 40)))
            self.assertEqual(
                crc16_kermit(a + b),
                crc16_kermit(b, crc16_kermit(a)),
            )


if __name__ == "__main__":
    unittest.main()