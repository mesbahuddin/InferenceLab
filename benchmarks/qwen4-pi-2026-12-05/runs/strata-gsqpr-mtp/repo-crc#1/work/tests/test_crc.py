import unittest

from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit

CHECK = b"123456789"

# (function, init value for empty data, check value for b'123456789')
CASES = [
    (crc16_ccitt_false, 0xFFFF, 0x29B1),
    (crc16_xmodem, 0x0000, 0x31C3),
    (crc16_kermit, 0x0000, 0x2189),
]


class TestCrc(unittest.TestCase):
    def test_empty(self):
        for fn, init, _ in CASES:
            self.assertEqual(fn(b""), init)

    def test_check_values(self):
        for fn, _, check in CASES:
            self.assertEqual(fn(CHECK), check)

    def test_16bit_range(self):
        for fn, _, _ in CASES:
            result = fn(CHECK)
            self.assertIsInstance(result, int)
            self.assertTrue(0 <= result <= 0xFFFF)

    def test_chainable(self):
        a, b = b"hello ", b"world"
        for fn, _, _ in CASES:
            self.assertEqual(fn(b, fn(a)), fn(a + b))

    def test_chainable_empty_suffix(self):
        for fn, _, _ in CASES:
            a = CHECK
            self.assertEqual(fn(b"", fn(a)), fn(a))

    def test_long_data_matches_byte_by_byte(self):
        data = bytes(range(256)) * 4
        chunks = [data[i:i + 37] for i in range(0, len(data), 37)]
        for fn, init, _ in CASES:
            chunked = init
            for chunk in chunks:
                chunked = fn(chunk, chunked)
            self.assertEqual(fn(data, init), chunked)


if __name__ == "__main__":
    unittest.main()