import unittest

from crc import crc16_ccitt_false, crc16_kermit, crc16_xmodem

CASES = [
    ("crc16_ccitt_false", crc16_ccitt_false, 0xFFFF, 0x29B1),
    ("crc16_xmodem", crc16_xmodem, 0x0000, 0x31C3),
    ("crc16_kermit", crc16_kermit, 0x0000, 0x2189),
]


class TestCheckValues(unittest.TestCase):
    def test_check_value(self):
        for name, fn, init, expected in CASES:
            with self.subTest(crc=name):
                self.assertEqual(fn(b"123456789"), expected)
                # Explicit init must agree with the default.
                self.assertEqual(fn(b"123456789", init), expected)

    def test_empty(self):
        for name, fn, init, _ in CASES:
            with self.subTest(crc=name):
                self.assertEqual(fn(b""), init)

    def test_result_is_16_bit_unsigned(self):
        for name, fn, _, _ in CASES:
            with self.subTest(crc=name):
                for data in (b"", b"\x00", b"\xff" * 64, bytes(range(256))):
                    value = fn(data)
                    self.assertIsInstance(value, int)
                    self.assertGreaterEqual(value, 0)
                    self.assertLessEqual(value, 0xFFFF)


class TestChainable(unittest.TestCase):
    def test_chain_equals_concat(self):
        chunks = [b"", b"a", b"\x00\x01\x02", bytes(range(256)), b"123456789"]
        for name, fn, _, _ in CASES:
            with self.subTest(crc=name):
                running = fn(b"")
                prefix = b""
                for chunk in chunks:
                    # Chaining with the running value must equal CRC of the
                    # concatenation of everything seen so far.
                    self.assertEqual(fn(chunk, running), fn(prefix + chunk))
                    running = fn(chunk, running)
                    prefix += chunk

    def test_chain_single_bytes_matches_whole(self):
        data = b"the quick brown fox jumps over the lazy dog"
        for name, fn, _, _ in CASES:
            with self.subTest(crc=name):
                running = fn(b"")
                for byte in data:
                    running = fn(bytes([byte]), running)
                self.assertEqual(running, fn(data))

    def test_chain_with_arbitrary_init(self):
        a, b = b"\x01\x02\x03", b"\x04\x05"
        for name, fn, _, _ in CASES:
            for init in (0x0000, 0x1234, 0xABCD, 0xFFFF):
                with self.subTest(crc=name, init=hex(init)):
                    self.assertEqual(fn(b, crc=fn(a, init)), fn(a + b, init))


if __name__ == "__main__":
    unittest.main()