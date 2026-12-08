import unittest
from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit


class TestCrc(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)
        self.assertEqual(crc16_xmodem(b""), 0x0000)
        self.assertEqual(crc16_kermit(b""), 0x0000)

    def test_check_values(self):
        data = b"123456789"
        self.assertEqual(crc16_ccitt_false(data), 0x29B1)
        self.assertEqual(crc16_xmodem(data), 0x31C3)
        self.assertEqual(crc16_kermit(data), 0x2189)

    def test_results_are_16_bit(self):
        for fn in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            for data in (b"\x00", b"\xff" * 16, bytes(range(256))):
                result = fn(data)
                self.assertIsInstance(result, int)
                self.assertTrue(0 <= result <= 0xFFFF)

    def test_chainable(self):
        a, b = b"hello ", b"world!"
        for fn, init in ((crc16_ccitt_false, 0xFFFF),
                         (crc16_xmodem, 0x0000),
                         (crc16_kermit, 0x0000)):
            with self.subTest(fn=fn.__name__):
                self.assertEqual(fn(a + b), fn(b, fn(a)))

    def test_known_vector_xmodem(self):
        # CRC-16/XMODEM of a single zero byte is 0x0000
        self.assertEqual(crc16_xmodem(b"\x00"), 0x0000)

    def test_known_vector_kermit(self):
        # CRC of all-ones input, common kermit test
        self.assertEqual(crc16_kermit(b"\x00"), 0x0000)


if __name__ == "__main__":
    unittest.main()