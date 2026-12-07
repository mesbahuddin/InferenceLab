import unittest
from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit


class TestCrc(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)


class TestCheckValues(unittest.TestCase):
    def test_ccitt_false_check(self):
        self.assertEqual(crc16_ccitt_false(b"123456789"), 0x29B1)

    def test_xmodem_check(self):
        self.assertEqual(crc16_xmodem(b"123456789"), 0x31C3)

    def test_kermit_check(self):
        self.assertEqual(crc16_kermit(b"123456789"), 0x2189)

    def test_empty_values(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)
        self.assertEqual(crc16_xmodem(b""), 0)
        self.assertEqual(crc16_kermit(b""), 0)


class TestChaining(unittest.TestCase):
    functions = (crc16_ccitt_false, crc16_xmodem, crc16_kermit)
    messages = (b"123456789", b"", b"a", b"\x00\x01\x02\xfe\xff", b"The quick brown fox")

    def test_chaining_all_splits(self):
        for f in self.functions:
            for data in self.messages:
                full = f(data)
                for i in range(len(data) + 1):
                    chained = f(data[i:], f(data[:i]))
                    self.assertEqual(chained, full, f"{f.__name__} split at {i} of {data!r}")

    def test_chaining_two_parts(self):
        for f in self.functions:
            a, b = b"123456789", b"abc\x00\xff"
            self.assertEqual(f(b, f(a)), f(a + b))
            self.assertEqual(f(b"", f(a)), f(a))
            self.assertEqual(f(a, f(b"")), f(a))


class TestRange(unittest.TestCase):
    def test_results_in_range(self):
        data = bytes(range(256))
        for f in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            value = f(data)
            self.assertIsInstance(value, int)
            self.assertGreaterEqual(value, 0)
            self.assertLessEqual(value, 0xFFFF)
            for i in range(0, len(data) + 1, 17):
                value = f(data[i:])
                self.assertLessEqual(value, 0xFFFF)


if __name__ == "__main__":
    unittest.main()