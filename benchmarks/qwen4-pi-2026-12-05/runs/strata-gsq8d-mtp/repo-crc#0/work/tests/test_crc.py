import unittest

from crc import crc16_ccitt_false, crc16_kermit, crc16_xmodem

CHECK = b"123456789"

ALL = {
    "crc16_ccitt_false": crc16_ccitt_false,
    "crc16_xmodem": crc16_xmodem,
    "crc16_kermit": crc16_kermit,
}

INIT = {
    "crc16_ccitt_false": 0xFFFF,
    "crc16_xmodem": 0x0000,
    "crc16_kermit": 0x0000,
}

CHECK_VALUE = {
    "crc16_ccitt_false": 0x29B1,
    "crc16_xmodem": 0x31C3,
    "crc16_kermit": 0x2189,
}


class TestCrc(unittest.TestCase):
    def test_check_values(self):
        for name, fn in ALL.items():
            with self.subTest(name):
                self.assertEqual(fn(CHECK), CHECK_VALUE[name])

    def test_empty(self):
        for name, fn in ALL.items():
            with self.subTest(name):
                self.assertEqual(fn(b""), INIT[name])

    def test_results_are_16_bit_unsigned(self):
        for name, fn in ALL.items():
            with self.subTest(name):
                crc = fn(bytes(range(256)))
                self.assertIsInstance(crc, int)
                self.assertTrue(0 <= crc <= 0xFFFF)

    def test_chainable(self):
        parts = [b"123456789", b"\x00\x01\x02", bytes(range(256)), b""]
        for name, fn in ALL.items():
            with self.subTest(name):
                # Chain by feeding the running crc back in as the init.
                acc = fn(parts[0])
                for p in parts[1:]:
                    acc = fn(p, acc)
                self.assertEqual(acc, fn(b"".join(parts)))
                # Chain from an arbitrary non-default starting crc.
                start = 0xA5A5
                self.assertEqual(
                    fn(parts[1], fn(parts[0], start)),
                    fn(parts[0] + parts[1], start),
                )

    def test_chainable_with_explicit_init_arg(self):
        # fn(b, init) must behave as a continuation: splitting the input and
        # chaining through the intermediate crc gives the same result.
        data = bytes(range(64))
        for init in (0x0000, 0x1234, 0xFFFF):
            with self.subTest(init=init):
                expected = crc16_ccitt_false(data, init)
                mid = len(data) // 2
                self.assertEqual(
                    crc16_ccitt_false(data[mid:], crc16_ccitt_false(data[:mid], init)),
                    expected,
                )
                self.assertEqual(
                    crc16_xmodem(data, init),
                    crc16_xmodem(data[mid:], crc16_xmodem(data[:mid], init)),
                )
                self.assertEqual(
                    crc16_kermit(data, init),
                    crc16_kermit(data[mid:], crc16_kermit(data[:mid], init)),
                )


if __name__ == "__main__":
    unittest.main()