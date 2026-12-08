import unittest
from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit

CHECK = b"123456789"


class TestCrc(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)

    def test_empty_zero_init(self):
        self.assertEqual(crc16_xmodem(b""), 0x0000)
        self.assertEqual(crc16_kermit(b""), 0x0000)

    def test_check_values(self):
        self.assertEqual(crc16_ccitt_false(CHECK), 0x29B1)
        self.assertEqual(crc16_xmodem(CHECK), 0x31C3)
        self.assertEqual(crc16_kermit(CHECK), 0x2189)

    def test_results_are_16_bit(self):
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            crc = fn(CHECK)
            self.assertIsInstance(crc, int)
            self.assertTrue(0 <= crc <= 0xFFFF)

    def test_chainable(self):
        a, b = b"some data", b"more data"
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            self.assertEqual(fn(b, fn(a)), fn(a + b), msg=fn.__name__)
            self.assertEqual(fn(a, fn(b, fn(a))), fn(a + b + a), msg=fn.__name__)

    def test_kermit_is_not_reflected_msb(self):
        # Sanity: KERMIT differs from XMODEM for the same input
        self.assertNotEqual(crc16_kermit(CHECK), crc16_xmodem(CHECK))


if __name__ == "__main__":
    unittest.main()
