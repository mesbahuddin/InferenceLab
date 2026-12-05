import unittest
from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit

CHECKS = [
    (crc16_ccitt_false, 0xFFFF, 0x29B1),
    (crc16_xmodem, 0, 0x31C3),
    (crc16_kermit, 0, 0x2189),
]


class TestCrc(unittest.TestCase):
    def test_empty(self):
        for fn, init, _ in CHECKS:
            self.assertEqual(fn(b""), init)

    def test_check_value(self):
        for fn, _, expected in CHECKS:
            self.assertEqual(fn(b"123456789"), expected)

    def test_chainable(self):
        import random
        random.seed(42)
        for fn, _, _ in CHECKS:
            a = bytes(random.getrandbits(8) for _ in range(10))
            b = bytes(random.getrandbits(8) for _ in range(15))
            self.assertEqual(fn(a + b), fn(b, fn(a)))

    def test_16bit_range(self):
        for fn, _, _ in CHECKS:
            for data in (b"\x00", b"\xff" * 8, bytes(range(256))):
                self.assertTrue(0 <= fn(data) <= 0xFFFF)


if __name__ == "__main__":
    unittest.main()