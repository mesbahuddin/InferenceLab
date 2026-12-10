import unittest
from crc import crc16_ccitt_false


class TestCrc(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)


if __name__ == "__main__":
    unittest.main()
