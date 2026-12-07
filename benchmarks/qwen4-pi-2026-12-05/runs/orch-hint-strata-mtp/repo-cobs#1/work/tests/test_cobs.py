import random
import unittest

from cobs import encode, decode


def hexs(n):
    """Bytes 01..n inclusive."""
    return bytes(range(1, n + 1))


class TestCobsVectors(unittest.TestCase):
    VECTORS = [
        (b"", b"\x01"),
        (b"\x00", b"\x01\x01"),
        (b"\x00\x00", b"\x01\x01\x01"),
        (b"\x11\x22\x00\x33", b"\x03\x11\x22\x02\x33"),
        (b"\x11\x22\x33\x44", b"\x05\x11\x22\x33\x44"),
        (b"\x11\x00\x00\x00", b"\x02\x11\x01\x01\x01"),
        (hexs(0xFE), b"\xFF" + hexs(0xFE)),
        (b"\x00" + hexs(0xFE), b"\x01\xFF" + hexs(0xFE)),
        (hexs(0xFF), b"\xFF" + hexs(0xFE) + b"\x02\xFF"),
        (bytes(range(2, 0x100)) + b"\x00", b"\xFF" + bytes(range(2, 0x100)) + b"\x01\x01"),
        (bytes(range(3, 0x100)) + b"\x00\x01", b"\xFE" + bytes(range(3, 0x100)) + b"\x02\x01"),
    ]

    def test_encode_vectors(self):
        for data, expected in self.VECTORS:
            self.assertEqual(encode(data), expected, msg=f"encode({data[:20]!r}...)")

    def test_decode_vectors(self):
        for data, expected in self.VECTORS:
            self.assertEqual(decode(expected), data, msg=f"decode({expected[:20]!r}...)")


class TestCobsLongRuns(unittest.TestCase):
    def test_long_nonzero_runs(self):
        for length in (253, 254, 255, 300, 508, 509, 1000):
            data = b"\x01" * length
            self.assertEqual(decode(encode(data)), data)
            # encoded form: ceil-ish framing per 254-byte blocks
            enc = encode(data)
            self.assertTrue(all(b != 0 for b in enc))

    def test_long_runs_with_zeros_at_ends(self):
        for length in (253, 254, 255, 300, 508, 509, 1000):
            for prefix, suffix in ((b"", b""), (b"\x00", b""), (b"", b"\x00"), (b"\x00", b"\x00")):
                data = prefix + b"\x41" * length + suffix
                self.assertEqual(decode(encode(data)), data)

    def test_long_runs_interleaved_zeros(self):
        for length in (253, 254, 255, 300, 508, 509, 1000):
            data = b"\x00".join(b"\x7f" * length for _ in range(4))
            self.assertEqual(decode(encode(data)), data)

    def test_no_zero_bytes_in_encoding(self):
        data = bytes(random.randrange(1, 256) for _ in range(1000))
        self.assertNotIn(0, encode(data))


class TestCobsRoundTrip(unittest.TestCase):
    def test_random_roundtrips(self):
        rng = random.Random(1234)
        for _ in range(500):
            n = rng.randrange(0, 600)
            data = bytes(rng.randrange(256) for _ in range(n))
            self.assertEqual(decode(encode(data)), data)

    def test_random_roundtrips_heavy_zeros(self):
        rng = random.Random(5678)
        for _ in range(500):
            n = rng.randrange(0, 600)
            data = bytes(rng.choice((0, 0, 0, 1, 2, 255)) for _ in range(n))
            self.assertEqual(decode(encode(data)), data)

    def test_all_single_bytes(self):
        for b in range(256):
            data = bytes([b])
            self.assertEqual(decode(encode(data)), data)

    def test_exhaustive_short(self):
        # all byte pairs and triples over a small alphabet
        alphabet = (b"\x00\x01\xff",)
        for n in range(4):
            for combo in range(len(alphabet[0]) ** n):
                data = b""
                c = combo
                for _ in range(n):
                    data += bytes([alphabet[0][c % 3]])
                    c //= 3
                self.assertEqual(decode(encode(data)), data)


class TestCobsMalformed(unittest.TestCase):
    def test_zero_byte_inside(self):
        for bad in (b"\x00", b"\x03\x11\x22\x00", b"\x02\x11\x00\x01"):
            with self.assertRaises(ValueError):
                decode(bad)

    def test_code_past_end(self):
        for bad in (b"\x05\x11\x22", b"\xFF", b"\x02\x11\x22\x33\x44"):
            with self.assertRaises(ValueError):
                decode(bad)

    def test_valid_minimal(self):
        self.assertEqual(decode(b"\x01"), b"")
        self.assertEqual(decode(b"\x01\x01"), b"\x00")


if __name__ == "__main__":
    unittest.main()
