import random
import unittest

from crc import crc16_ccitt_false, crc16_kermit, crc16_xmodem

FUNCS = (crc16_ccitt_false, crc16_xmodem, crc16_kermit)


class TestCrc(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)

    def test_check_values(self):
        data = b"123456789"
        self.assertEqual(crc16_ccitt_false(data), 0x29B1)
        self.assertEqual(crc16_xmodem(data), 0x31C3)
        self.assertEqual(crc16_kermit(data), 0x2189)

    def test_empty_returns_init(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)
        self.assertEqual(crc16_xmodem(b""), 0)
        self.assertEqual(crc16_kermit(b""), 0)

    def test_chaining(self):
        data = b"123456789"
        blob = bytes(range(256))
        splits = [
            (b"", data),
            (data, b""),
            (data[:1], data[1:]),
            (data[:4], data[4:]),
            (data[:8], data[8:]),
            (blob, b""),
            (b"", blob),
            (blob[:1], blob[1:]),
            (blob[:128], blob[128:]),
            (blob[:255], blob[255:]),
        ]
        for f in FUNCS:
            init = f(b"")
            for a, b in splits:
                whole = f(a + b)
                chained = f(b, f(a))
                self.assertEqual(chained, whole, f"{f.__name__} split at {len(a)}")
                self.assertEqual(f(a + b), f(b, f(a)))
            # init must be the chain seed
            self.assertEqual(f(data, init), f(data))

    def test_range(self):
        rnd = random.Random(1234)
        for _ in range(200):
            data = bytes(rnd.randrange(256) for _ in range(rnd.randrange(0, 40)))
            for f in FUNCS:
                v = f(data)
                self.assertIsInstance(v, int)
                self.assertGreaterEqual(v, 0)
                self.assertLessEqual(v, 0xFFFF)

    def test_accepts_bytearray(self):
        data = bytearray(b"123456789")
        self.assertEqual(crc16_ccitt_false(data), 0x29B1)
        self.assertEqual(crc16_xmodem(data), 0x31C3)
        self.assertEqual(crc16_kermit(data), 0x2189)
        self.assertEqual(crc16_ccitt_false(bytearray()), 0xFFFF)
        # bytearray chunk equals bytes chunk
        self.assertEqual(crc16_xmodem(bytearray(b"abc")), crc16_xmodem(b"abc"))


if __name__ == "__main__":
    unittest.main()