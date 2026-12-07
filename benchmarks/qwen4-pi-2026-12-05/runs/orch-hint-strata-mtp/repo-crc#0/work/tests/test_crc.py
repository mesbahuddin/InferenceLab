import unittest
from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit

ALL_FUNCS = [crc16_ccitt_false, crc16_xmodem, crc16_kermit]


class TestCrcCheckValues(unittest.TestCase):
    def test_ccitt_false_check(self):
        self.assertEqual(crc16_ccitt_false(b"123456789"), 0x29B1)

    def test_xmodem_check(self):
        self.assertEqual(crc16_xmodem(b"123456789"), 0x31C3)

    def test_kermit_check(self):
        self.assertEqual(crc16_kermit(b"123456789"), 0x2189)


class TestCrcEmpty(unittest.TestCase):
    def test_empty_ccitt_false(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)

    def test_empty_xmodem(self):
        self.assertEqual(crc16_xmodem(b""), 0)

    def test_empty_kermit(self):
        self.assertEqual(crc16_kermit(b""), 0)


class TestCrcChaining(unittest.TestCase):
    def _check_chain(self, func, data, splits):
        full = func(data)
        for i in splits:
            a, b = data[:i], data[i:]
            self.assertEqual(func(b, func(a)), full, f"split at {i}")

    def test_ccitt_false_chaining(self):
        data = b"123456789"
        self._check_chain(crc16_ccitt_false, data, [0, 1, 4, 5, 8, 9])
        other = bytes(range(256)) + b"\x00\xff\x7f"
        self._check_chain(crc16_ccitt_false, other, [0, 3, 128, 258, len(other) - 1])

    def test_xmodem_chaining(self):
        data = b"123456789"
        self._check_chain(crc16_xmodem, data, [0, 1, 4, 5, 8, 9])
        other = bytes(range(256)) + b"\x00\xff\x7f"
        self._check_chain(crc16_xmodem, other, [0, 3, 128, 258, len(other) - 1])

    def test_kermit_chaining(self):
        data = b"123456789"
        self._check_chain(crc16_kermit, data, [0, 1, 4, 5, 8, 9])
        other = bytes(range(256)) + b"\x00\xff\x7f"
        self._check_chain(crc16_kermit, other, [0, 3, 128, 258, len(other) - 1])


class TestCrcRange(unittest.TestCase):
    def test_results_within_16_bits(self):
        for func in ALL_FUNCS:
            for data in [b"", b"\x00", b"\xff" * 32, bytes(range(256)),
                         bytes([0xAB, 0xCD, 0xEF]), b"123456789"]:
                result = func(data)
                self.assertIsInstance(result, int)
                self.assertGreaterEqual(result, 0)
                self.assertLessEqual(result, 0xFFFF)


if __name__ == "__main__":
    unittest.main()