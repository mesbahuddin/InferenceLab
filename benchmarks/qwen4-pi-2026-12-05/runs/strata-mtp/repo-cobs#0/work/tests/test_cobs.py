import unittest
from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_long_run_of_nonzero_bytes(self):
        # 300-byte sensor dump with no zeros used to crash encode().
        x = bytes(range(1, 255))[:300]  # long run, no zeros
        self.assertEqual(decode(encode(x)), x)

    def test_all_zero_runs(self):
        x = b"\x00" * 500
        self.assertEqual(decode(encode(x)), x)

    def test_mixed_long_runs(self):
        x = bytes([1, 2, 3]) * 100 + b"\x00" + bytes([4, 5]) * 200
        self.assertEqual(decode(encode(x)), x)

    def test_exact_254_and_255_byte_runs(self):
        for length in (253, 254, 255, 508, 509):
            x = b"\x07" * length
            enc = encode(x)
            self.assertEqual(decode(enc), x)
            if length >= 254:
                self.assertEqual(enc[0], 0xFF)

    def test_known_vectors(self):
        # COBS examples (without the trailing 0x00 delimiter).
        self.assertEqual(encode(b"\x00"), b"\x01\x01")
        self.assertEqual(encode(b"\x00\x00\x00"), b"\x01\x01\x01\x01")
        self.assertEqual(encode(b"\x11\x22\x00\x00\x33"), b"\x03\x11\x22\x01\x02\x33")

    def test_decode_zero_byte_raises(self):
        with self.assertRaises(ValueError):
            decode(b"\x02\x11\x00\x33")

    def test_decode_code_past_end_raises(self):
        with self.assertRaises(ValueError):
            decode(b"\x05\x11\x22")
        with self.assertRaises(ValueError):
            decode(b"\xff\x01")  # 0xFF needs 254 following bytes

    def test_decode_empty_raises(self):
        with self.assertRaises(ValueError):
            decode(b"")


    def test_roundtrip_exhaustive_small(self):
        import itertools
        for length in range(0, 4):
            for x in itertools.product([0, 1, 2], repeat=length):
                x = bytes(x)
                self.assertEqual(decode(encode(x)), x, msg=repr(x))


if __name__ == "__main__":
    unittest.main()
