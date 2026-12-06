import unittest
from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit

CHECK_DATA = b"123456789"

CASES = [
    ("ccitt_false", crc16_ccitt_false, 0xFFFF, 0x29B1),
    ("xmodem", crc16_xmodem, 0x0000, 0x31C3),
    ("kermit", crc16_kermit, 0x0000, 0x2189),
]


class TestCrc(unittest.TestCase):
    def test_empty(self):
        for name, fn, init, _ in CASES:
            with self.subTest(name):
                self.assertEqual(fn(b""), init)

    def test_check_value(self):
        for name, fn, _, expected in CASES:
            with self.subTest(name):
                self.assertEqual(fn(CHECK_DATA), expected)

    def test_chainable(self):
        for name, fn, _, _ in CASES:
            with self.subTest(name):
                a = b"hello "
                b = b"world"
                self.assertEqual(fn(a + b), fn(b, fn(a)))
                self.assertEqual(fn(a + b + a), fn(a, fn(b, fn(a))))
                # arbitrary initial value chains too
                c = 0x1234
                self.assertEqual(fn(a + b, c), fn(b, fn(a, c)))

    def test_result_is_16_bit(self):
        for name, fn, _, _ in CASES:
            with self.subTest(name):
                for data in (b"", b"\x00", b"\xff" * 64, bytes(range(256))):
                    crc = fn(data)
                    self.assertIsInstance(crc, int)
                    self.assertTrue(0 <= crc <= 0xFFFF)

    def test_random_data_chain(self):
        import random
        rng = random.Random(42)
        for name, fn, _, _ in CASES:
            with self.subTest(name):
                chunks = [bytes(rng.getrandbits(8) for _ in range(rng.randrange(0, 20)))
                          for _ in range(5)]
                expected = fn(b"".join(chunks))
                crc = fn(chunks[0])
                for chunk in chunks[1:]:
                    crc = fn(chunk, crc)
                self.assertEqual(crc, expected)


if __name__ == "__main__":
    unittest.main()
