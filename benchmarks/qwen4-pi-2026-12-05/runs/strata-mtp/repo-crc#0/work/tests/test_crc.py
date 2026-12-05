import unittest
from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit


class TestCrc(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)
        self.assertEqual(crc16_xmodem(b""), 0x0000)
        self.assertEqual(crc16_kermit(b""), 0x0000)

    def test_check_values(self):
        msg = b"123456789"
        self.assertEqual(crc16_ccitt_false(msg), 0x29B1)
        self.assertEqual(crc16_xmodem(msg), 0x31C3)
        self.assertEqual(crc16_kermit(msg), 0x2189)

    def test_chainable(self):
        a, b = b"\x01\x02\x03", b"\xfe\xfd"
        self.assertEqual(
            crc16_ccitt_false(b, crc16_ccitt_false(a)), crc16_ccitt_false(a + b)
        )
        self.assertEqual(
            crc16_xmodem(b, crc16_xmodem(a)), crc16_xmodem(a + b)
        )
        self.assertEqual(
            crc16_kermit(b, crc16_kermit(a)), crc16_kermit(a + b)
        )

    def test_16bit_range(self):
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            crc = fn(b"\xff" * 10)
            self.assertIsInstance(crc, int)
            self.assertTrue(0 <= crc <= 0xFFFF)


if __name__ == "__main__":
    unittest.main()
