import unittest
from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit


class TestCrc(unittest.TestCase):
    def test_ccitt_false_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)

    def test_ccitt_false_check(self):
        self.assertEqual(crc16_ccitt_false(b"123456789"), 0x29B1)

    def test_xmodem_empty(self):
        self.assertEqual(crc16_xmodem(b""), 0)

    def test_xmodem_check(self):
        self.assertEqual(crc16_xmodem(b"123456789"), 0x31C3)

    def test_kermit_empty(self):
        self.assertEqual(crc16_kermit(b""), 0)

    def test_kermit_check(self):
        self.assertEqual(crc16_kermit(b"123456789"), 0x2189)

    def test_results_are_16bit(self):
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            self.assertTrue(0 <= fn(b"\x00\x01\xfe\xff\x80") <= 0xFFFF)

    def test_ccitt_false_chain(self):
        a, b = b"hello", b"world"
        self.assertEqual(
            crc16_ccitt_false(b, crc16_ccitt_false(a)),
            crc16_ccitt_false(a + b),
        )

    def test_xmodem_chain(self):
        a, b = b"hello", b"world"
        self.assertEqual(
            crc16_xmodem(b, crc16_xmodem(a)),
            crc16_xmodem(a + b),
        )

    def test_kermit_chain(self):
        a, b = b"hello", b"world"
        self.assertEqual(
            crc16_kermit(b, crc16_kermit(a)),
            crc16_kermit(a + b),
        )

    def test_chain_matches_incremental_byte(self):
        # Chaining byte-by-byte must equal a single pass for each algorithm.
        data = b"the quick brown fox jumps over the lazy dog"
        self.assertEqual(
            crc16_ccitt_false(data[-1:], crc16_ccitt_false(data[:-1])),
            crc16_ccitt_false(data),
        )
        self.assertEqual(
            crc16_xmodem(data[-1:], crc16_xmodem(data[:-1])),
            crc16_xmodem(data),
        )
        self.assertEqual(
            crc16_kermit(data[-1:], crc16_kermit(data[:-1])),
            crc16_kermit(data),
        )


if __name__ == "__main__":
    unittest.main()