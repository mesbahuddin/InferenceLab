import unittest
from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit


class TestCrc(unittest.TestCase):
    def test_ccitt_false_check(self):
        self.assertEqual(crc16_ccitt_false(b"123456789"), 0x29B1)

    def test_ccitt_false_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)

    def test_xmodem_check(self):
        self.assertEqual(crc16_xmodem(b"123456789"), 0x31C3)

    def test_xmodem_empty(self):
        self.assertEqual(crc16_xmodem(b""), 0x0000)

    def test_kermit_check(self):
        self.assertEqual(crc16_kermit(b"123456789"), 0x2189)

    def test_kermit_empty(self):
        self.assertEqual(crc16_kermit(b""), 0x0000)

    def test_chainability(self):
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            a, b = b"hello ", b"world\x00\xff"
            self.assertEqual(fn(a + b), fn(b, fn(a)), fn.__name__)

    def test_result_is_16bit(self):
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            r = fn(bytes(range(256)))
            self.assertIsInstance(r, int)
            self.assertTrue(0 <= r <= 0xFFFF)


if __name__ == "__main__":
    unittest.main()