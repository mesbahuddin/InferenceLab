import unittest

from crc import crc16_ccitt_false, crc16_kermit, crc16_xmodem

CHECK = b"123456789"


class TestCrc(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)
        self.assertEqual(crc16_xmodem(b""), 0x0000)
        self.assertEqual(crc16_kermit(b""), 0x0000)

    def test_check_values(self):
        self.assertEqual(crc16_ccitt_false(CHECK), 0x29B1)
        self.assertEqual(crc16_xmodem(CHECK), 0x31C3)
        self.assertEqual(crc16_kermit(CHECK), 0x2189)

    def test_result_is_16_bit(self):
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            value = fn(b"\x00\xff\x55\xaa")
            self.assertIsInstance(value, int)
            self.assertTrue(0 <= value <= 0xFFFF)

    def test_chainable(self):
        a = b"hello "
        b = b"world!"
        for fn, init in (
            (crc16_ccitt_false, 0xFFFF),
            (crc16_xmodem, 0x0000),
            (crc16_kermit, 0x0000),
        ):
            chained = fn(b, fn(a, init))
            self.assertEqual(chained, fn(a + b))
            # chaining across three pieces too
            chained = fn(CHECK, fn(b, fn(a, init)))
            self.assertEqual(chained, fn(a + b + CHECK))

    def test_chaining_matches_independent(self):
        # Chained computation with intermediate crc passed explicitly
        self.assertEqual(
            crc16_ccitt_false(CHECK, crc16_ccitt_false(CHECK)),
            crc16_ccitt_false(CHECK + CHECK),
        )
        self.assertEqual(
            crc16_xmodem(CHECK, crc16_xmodem(CHECK)),
            crc16_xmodem(CHECK + CHECK),
        )
        self.assertEqual(
            crc16_kermit(CHECK, crc16_kermit(CHECK)),
            crc16_kermit(CHECK + CHECK),
        )


if __name__ == "__main__":
    unittest.main()