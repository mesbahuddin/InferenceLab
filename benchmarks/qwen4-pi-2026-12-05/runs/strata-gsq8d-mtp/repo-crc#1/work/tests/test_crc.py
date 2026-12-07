import unittest
from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit


class TestCrc(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)
        self.assertEqual(crc16_xmodem(b""), 0)
        self.assertEqual(crc16_kermit(b""), 0)

    def test_check_values(self):
        self.assertEqual(crc16_ccitt_false(b"123456789"), 0x29B1)
        self.assertEqual(crc16_xmodem(b"123456789"), 0x31C3)
        self.assertEqual(crc16_kermit(b"123456789"), 0x2189)

    def test_16bit_range(self):
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            r = fn(bytes(range(256)))
            self.assertIsInstance(r, int)
            self.assertTrue(0 <= r <= 0xFFFF)

    def test_chainable(self):
        a = b"hello, "
        b = b"world!"
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            self.assertEqual(fn(b, fn(a)), fn(a + b))

    def test_chain_increments(self):
        fn = crc16_ccitt_false
        crc = 0xFFFF
        for i in range(20):
            crc = fn(bytes([i]), crc)
            self.assertEqual(crc, fn(bytes(range(i + 1))))


if __name__ == "__main__":
    unittest.main()