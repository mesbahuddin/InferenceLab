import unittest
from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit

CHECK = b"123456789"


class TestVariants(unittest.TestCase):
    def test_check_values(self):
        self.assertEqual(crc16_ccitt_false(CHECK), 0x29B1)
        self.assertEqual(crc16_xmodem(CHECK), 0x31C3)
        self.assertEqual(crc16_kermit(CHECK), 0x2189)

    def test_empty(self):
        self.assertEqual(crc16_xmodem(b""), 0)
        self.assertEqual(crc16_kermit(b""), 0)

    def test_chainable(self):
        a, b = b"hello ", b"world!"
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            self.assertEqual(fn(a + b), fn(b, fn(a)), fn.__name__)

    def test_16bit_range(self):
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            self.assertTrue(0 <= fn(CHECK) <= 0xFFFF)


if __name__ == "__main__":
    unittest.main()
