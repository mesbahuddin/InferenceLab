import unittest
from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit

ALL = {
    "ccitt_false": (crc16_ccitt_false, 0xFFFF),
    "xmodem": (crc16_xmodem, 0),
    "kermit": (crc16_kermit, 0),
}

CHECK = {
    "ccitt_false": 0x29B1,
    "xmodem": 0x31C3,
    "kermit": 0x2189,
}


class TestCrc(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)

    def test_check_values(self):
        for name, (func, _) in ALL.items():
            with self.subTest(func=name):
                self.assertEqual(func(b"123456789"), CHECK[name])

    def test_empty_returns_init(self):
        for name, (func, init) in ALL.items():
            with self.subTest(func=name):
                self.assertEqual(func(b""), init)

    def test_chaining(self):
        long = bytes(range(256)) * 3
        for name, (func, _) in ALL.items():
            for data in (b"123456789", long):
                splits = [0, 1, 5, len(data) // 2, len(data) - 1, len(data)]
                for i in splits:
                    a, b = data[:i], data[i:]
                    with self.subTest(func=name, split=i):
                        self.assertEqual(func(b, func(a)), func(data))
                # empty chunks
                with self.subTest(func=name, split="empty-a"):
                    self.assertEqual(func(data, func(b"")), func(data))
                with self.subTest(func=name, split="empty-b"):
                    self.assertEqual(func(b"", func(data)), func(data))

    def test_result_range(self):
        for name, (func, _) in ALL.items():
            for data in (b"", b"123456789", bytes(range(256)) * 3):
                with self.subTest(func=name):
                    result = func(data)
                    self.assertIsInstance(result, int)
                    self.assertGreaterEqual(result, 0)
                    self.assertLessEqual(result, 0xFFFF)


if __name__ == "__main__":
    unittest.main()