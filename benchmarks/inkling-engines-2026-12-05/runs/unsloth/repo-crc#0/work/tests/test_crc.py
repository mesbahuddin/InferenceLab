import unittest
from crc import crc16_ccitt_false, crc16_xmodem, crc16_kermit

CHECK = b'123456789'


class TestCrc(unittest.TestCase):
    def test_ccitt_false_empty(self):
        self.assertEqual(crc16_ccitt_false(b''), 0xFFFF)

    def test_ccitt_false_check(self):
        self.assertEqual(crc16_ccitt_false(CHECK), 0x29B1)

    def test_xmodem_empty(self):
        self.assertEqual(crc16_xmodem(b''), 0)

    def test_xmodem_check(self):
        self.assertEqual(crc16_xmodem(CHECK), 0x31C3)

    def test_kermit_empty(self):
        self.assertEqual(crc16_kermit(b''), 0)

    def test_kermit_check(self):
        self.assertEqual(crc16_kermit(CHECK), 0x2189)

    def test_chainable(self):
        a, b = b'1234', b'56789'
        for f in (crc16_ccitt_false, crc16_xmodem, crc16_kermit):
            with self.subTest(func=f.__name__):
                self.assertEqual(f(b, f(a)), f(a + b))

    def test_chainable_explicit_init(self):
        a, b = b'1234', b'56789'
        self.assertEqual(crc16_ccitt_false(b, crc16_ccitt_false(a, 0x1234)), crc16_ccitt_false(a + b, 0x1234))


if __name__ == '__main__':
    unittest.main()
