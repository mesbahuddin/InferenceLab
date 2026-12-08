import unittest

from crc import crc16_ccitt_false, crc16_kermit, crc16_xmodem

MSG = b"123456789"


class TestCrc(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)
        self.assertEqual(crc16_xmodem(b""), 0x0000)
        self.assertEqual(crc16_kermit(b""), 0x0000)

    def test_check_values(self):
        self.assertEqual(crc16_ccitt_false(MSG), 0x29B1)
        self.assertEqual(crc16_xmodem(MSG), 0x31C3)
        self.assertEqual(crc16_kermit(MSG), 0x2189)

    def test_chainable(self):
        a, b = b"hello ", b"world"
        self.assertEqual(
            crc16_ccitt_false(b, crc16_ccitt_false(a)),
            crc16_ccitt_false(a + b),
        )
        self.assertEqual(
            crc16_xmodem(b, crc16_xmodem(a)),
            crc16_xmodem(a + b),
        )
        self.assertEqual(
            crc16_kermit(b, crc16_kermit(a)),
            crc16_kermit(a + b),
        )

    def test_16bit(self):
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            result = fn(bytes(range(256)))
            self.assertIsInstance(result, int)
            self.assertTrue(0 <= result <= 0xFFFF)


if __name__ == "__main__":
    unittest.main()