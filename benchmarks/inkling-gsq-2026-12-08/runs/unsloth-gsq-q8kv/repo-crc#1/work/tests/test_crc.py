import unittest
from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit


class TestCrc(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)

    def test_ccitt_false_check_value(self):
        self.assertEqual(crc16_ccitt_false(b"123456789"), 0x29B1)

    def test_xmodem_check_value(self):
        self.assertEqual(crc16_xmodem(b"123456789"), 0x31C3)

    def test_kermit_check_value(self):
        self.assertEqual(crc16_kermit(b"123456789"), 0x2189)

    def test_init_defaults(self):
        self.assertEqual(crc16_xmodem(b""), 0)
        self.assertEqual(crc16_kermit(b""), 0)

    def test_chainability(self):
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            for a, b in [(b"", b""), (b"123456789", b""), (b"", b"123456789"),
                         (b"123456789", b"abcde"), (b"ab", b"123456789")]:
                self.assertEqual(fn(b, fn(a)), fn(a + b))

    def test_results_are_16_bit(self):
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            r = fn(b"\x00\xff" * 50)
            self.assertGreaterEqual(r, 0)
            self.assertLessEqual(r, 0xFFFF)


if __name__ == "__main__":
    unittest.main()
