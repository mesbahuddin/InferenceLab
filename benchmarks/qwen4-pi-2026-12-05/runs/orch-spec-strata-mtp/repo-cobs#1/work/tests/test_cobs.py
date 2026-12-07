import random
import unittest

from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_reference_vectors_encode(self):
        vectors = [
            (b"", b"\x01"),
            (b"\x00", b"\x01\x01"),
            (b"\x00\x00", b"\x01\x01\x01"),
            (b"\x11\x22\x00\x33", b"\x03\x11\x22\x02\x33"),
            (b"\x11\x22\x33\x44", b"\x05\x11\x22\x33\x44"),
            (b"\x11\x00\x00\x00", b"\x02\x11\x01\x01\x01"),
            # 254 non-zero bytes: exactly one full block, no extra byte.
            (bytes(range(1, 0xFF)), b"\xFF" + bytes(range(1, 0xFF))),
            # 0x00 followed by 01..FE: empty block, then one full block.
            (b"\x00" + bytes(range(1, 0xFF)), b"\x01\xFF" + bytes(range(1, 0xFF))),
            # 255 non-zero bytes: full block + 1-byte tail block.
            (bytes(range(1, 0x100)), b"\xFF" + bytes(range(1, 0xFF)) + b"\x02\xFF"),
            # 02..FF then 0x00: full block, empty implied-zero block, empty final.
            (bytes(range(2, 0x100)) + b"\x00", b"\xFF" + bytes(range(2, 0x100)) + b"\x01\x01"),
            # 03..FF then 00 01.
            (bytes(range(3, 0x100)) + b"\x00\x01",
             b"\xFE" + bytes(range(3, 0x100)) + b"\x02\x01"),
        ]
        for data, expected in vectors:
            with self.subTest(data=data[:8]):
                self.assertEqual(encode(data), expected)
                self.assertNotIn(0, expected)

    def test_reference_vectors_decode(self):
        vectors = [
            (b"\x01", b""),
            (b"\x01\x01", b"\x00"),
            (b"\x01\x01\x01", b"\x00\x00"),
            (b"\x03\x11\x22\x02\x33", b"\x11\x22\x00\x33"),
            (b"\x05\x11\x22\x33\x44", b"\x11\x22\x33\x44"),
            (b"\x02\x11\x01\x01\x01", b"\x11\x00\x00\x00"),
            (b"\xFF" + bytes(range(1, 0xFF)), bytes(range(1, 0xFF))),
            (b"\x01\xFF" + bytes(range(1, 0xFF)), b"\x00" + bytes(range(1, 0xFF))),
            (b"\xFF" + bytes(range(1, 0xFF)) + b"\x02\xFF", bytes(range(1, 0x100))),
            (b"\xFF" + bytes(range(2, 0x100)) + b"\x01\x01",
             bytes(range(2, 0x100)) + b"\x00"),
            (b"\xFE" + bytes(range(3, 0x100)) + b"\x02\x01",
             bytes(range(3, 0x100)) + b"\x00\x01"),
        ]
        for frame, expected in vectors:
            with self.subTest(expected=expected[:8]):
                self.assertEqual(decode(frame), expected)

    def test_long_nonzero_runs(self):
        for length in (300, 508, 509, 510, 1000):
            with self.subTest(length=length):
                data = bytes((i % 254) + 1 for i in range(length))  # no zero bytes
                enc = encode(data)
                self.assertNotIn(0, enc)
                self.assertEqual(decode(enc), data)
                # Overhead check: ceil(length / 254) code bytes.
                self.assertEqual(len(enc), length + (length + 253) // 254)

    def test_all_zero_runs(self):
        for length in (1, 2, 253, 254, 255):
            with self.subTest(length=length):
                data = b"\x00" * length
                enc = encode(data)
                self.assertEqual(enc, b"\x01" * (length + 1))
                self.assertNotIn(0, enc)
                self.assertEqual(decode(enc), data)

    def test_encoded_never_contains_zero(self):
        rng = random.Random(1234)
        for _ in range(200):
            length = rng.randrange(0, 300)
            data = bytes(rng.randrange(0, 256) for _ in range(length))
            self.assertNotIn(0, encode(data))

    def test_roundtrip_random(self):
        rng = random.Random(42)
        # Pure random data (mostly contains zeros).
        for _ in range(200):
            length = rng.randrange(0, 1001)
            data = bytes(rng.randrange(0, 256) for _ in range(length))
            self.assertEqual(decode(encode(data)), data)
        # Data guaranteed to have no zeros at all.
        for _ in range(100):
            length = rng.randrange(0, 1001)
            data = bytes(rng.randrange(1, 256) for _ in range(length))
            self.assertEqual(decode(encode(data)), data)
        # Data with sparse zeros.
        for _ in range(100):
            length = rng.randrange(0, 1001)
            data = bytes(
                0 if rng.random() < 0.05 else rng.randrange(1, 256)
                for _ in range(length)
            )
            self.assertEqual(decode(encode(data)), data)

    def test_roundtrip_boundary_lengths(self):
        rng = random.Random(7)
        for length in range(250, 260):
            data = bytes(rng.randrange(1, 256) for _ in range(length))
            self.assertEqual(decode(encode(data)), data)
            data = bytes(rng.randrange(0, 256) for _ in range(length))
            self.assertEqual(decode(encode(data)), data)

    def test_decode_rejects_zero_in_frame(self):
        for bad in (b"\x00", b"\x02\x11\x00\x22", b"\x05\x11\x22\x00"):
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    decode(bad)

    def test_decode_rejects_truncated_block(self):
        # Code 0x05 promises 4 data bytes but only 2 are present.
        with self.assertRaises(ValueError):
            decode(b"\x05\x11\x22")
        # Every proper truncation of a valid frame must either be rejected
        # or lose data (it must never decode back to the original).
        original = bytes(range(1, 256))
        full = encode(original)  # FF 01..FE 02 FF
        for cut in range(1, len(full)):
            with self.subTest(cut=cut):
                try:
                    result = decode(full[:cut])
                except ValueError:
                    continue
                self.assertNotEqual(result, original)
        # Specifically: a 0xFF code with too few bytes after it.
        with self.assertRaises(ValueError):
            decode(b"\xFF\x01\x02\x03")

    def test_decode_empty_frame_raises(self):
        with self.assertRaises(ValueError):
            decode(b"")


if __name__ == "__main__":
    unittest.main()