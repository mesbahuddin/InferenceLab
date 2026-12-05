import unittest
from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit


class TestCrc(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)

    def test_check_value(self):
        self.assertEqual(crc16_ccitt_false(b"123456789"), 0x29B1)

    def test_result_is_16_bit(self):
        for data in (b"", b"\x00", b"hello world", bytes(range(256))):
            crc = crc16_ccitt_false(data)
            self.assertIsInstance(crc, int)
            self.assertTrue(0 <= crc <= 0xFFFF)

    def test_chainable(self):
        a, b = b"\x01\x02\x03", b"\xfe\xff\x00"
        self.assertEqual(
            crc16_ccitt_false(b, crc16_ccitt_false(a)),
            crc16_ccitt_false(a + b),
        )


class TestXmodem(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_xmodem(b""), 0x0000)

    def test_check_value(self):
        self.assertEqual(crc16_xmodem(b"123456789"), 0x31C3)

    def test_result_is_16_bit(self):
        for data in (b"", b"\x00", b"hello world", bytes(range(256))):
            crc = crc16_xmodem(data)
            self.assertIsInstance(crc, int)
            self.assertTrue(0 <= crc <= 0xFFFF)

    def test_chainable(self):
        a, b = b"\x01\x02\x03", b"\xfe\xff\x00"
        self.assertEqual(
            crc16_xmodem(b, crc16_xmodem(a)),
            crc16_xmodem(a + b),
        )


class TestKermit(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_kermit(b""), 0x0000)

    def test_check_value(self):
        self.assertEqual(crc16_kermit(b"123456789"), 0x2189)

    def test_result_is_16_bit(self):
        for data in (b"", b"\x00", b"hello world", bytes(range(256))):
            crc = crc16_kermit(data)
            self.assertIsInstance(crc, int)
            self.assertTrue(0 <= crc <= 0xFFFF)

    def test_chainable(self):
        a, b = b"\x01\x02\x03", b"\xfe\xff\x00"
        self.assertEqual(
            crc16_kermit(b, crc16_kermit(a)),
            crc16_kermit(a + b),
        )


if __name__ == "__main__":
    unittest.main()
