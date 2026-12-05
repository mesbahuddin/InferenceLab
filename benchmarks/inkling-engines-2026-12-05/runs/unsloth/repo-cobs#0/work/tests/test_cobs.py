import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_long_run_no_zeros(self):
        # Regression: encode used to crash on long runs of non-zero bytes.
        x = b"x" * 300
        self.assertEqual(decode(encode(x)), x)
        self.assertEqual(decode(encode(b"x" * 1000)), b"x" * 1000)

    def test_roundtrip_with_zeros_and_long_runs(self):
        x = b"y" * 300 + b"\x00" + b"z" * 400
        self.assertEqual(decode(encode(x)), x)

    def test_decode_rejects_zero_byte_in_data(self):
        with self.assertRaises(ValueError):
            decode(b"\x01\x00\x01")

    def test_decode_rejects_code_past_end(self):
        for bad in (b"\x05ab", b"\xff\xff", b"\x04\x02\x02"):
            with self.assertRaises(ValueError):
                decode(bad)


if __name__ == "__main__":
    unittest.main()
