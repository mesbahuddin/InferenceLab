import random
import unittest

from cobs import encode, decode


class TestCobs(unittest.TestCase):
    def test_simple(self):
        self.assertEqual(encode(b"\x11\x22\x00\x33"), b"\x03\x11\x22\x02\x33")

    def test_roundtrip_short(self):
        for x in (b"", b"\x00", b"abc", b"a\x00b\x00"):
            self.assertEqual(decode(encode(x)), x)

    def test_empty_encodes_to_single_code(self):
        self.assertEqual(encode(b""), b"\x01")

    def test_known_vectors(self):
        # b"\x00" splits into two empty blocks, each encoded as code 0x01.
        self.assertEqual(encode(b"\x00"), b"\x01\x01")
        self.assertEqual(encode(b"\x00\x00"), b"\x01\x01\x01")
        # 254 non-zero bytes: one full block with code 0xFF.
        block254 = bytes(range(1, 255))  # 0x01..0xFE
        self.assertEqual(encode(block254), b"\xff" + block254)
        # 255 non-zero bytes 0x01..0xFF: full block, then 1 remaining byte.
        block255 = bytes(range(1, 256))
        self.assertEqual(encode(block255), b"\xff" + bytes(range(1, 255)) + b"\x02\xff")
        # 300-byte all-non-zero input: 0xFF + 254 bytes, then 46 bytes.
        data300 = bytes((i % 254) + 1 for i in range(300))
        self.assertEqual(
            encode(data300),
            b"\xff" + data300[:254] + bytes([47]) + data300[254:],
        )
        self.assertNotIn(0, encode(data300))

    def test_run_lengths(self):
        def nonzero(n):
            return bytes((i % 254) + 1 for i in range(n))

        for length in (253, 254, 255, 508, 509):
            data = nonzero(length)
            enc = encode(data)
            self.assertNotIn(0, enc)
            self.assertEqual(decode(enc), data)
            # Same data followed by a zero byte.
            data_z = data + b"\x00"
            enc_z = encode(data_z)
            self.assertNotIn(0, enc_z)
            self.assertEqual(decode(enc_z), data_z)

        # Exact expected codes for the boundaries.
        # 253 bytes: single short block, code 254 (0xFE).
        self.assertEqual(encode(nonzero(253)), bytes([254]) + nonzero(253))
        # 254 bytes: full block 0xFF, no remainder.
        self.assertEqual(encode(nonzero(254)), b"\xff" + nonzero(254))
        # 255 bytes: full block then 1-byte remainder (code 0x02).
        self.assertEqual(encode(nonzero(255)), b"\xff" + nonzero(254) + b"\x02" + nonzero(255)[254:])
        # 508 bytes: two full blocks, no trailing code (end of input).
        self.assertEqual(
            encode(nonzero(508)), b"\xff" + nonzero(254) + b"\xff" + nonzero(508)[254:]
        )
        # 508 bytes followed by zero: two full blocks + 0x01 + 0x01.
        self.assertEqual(
            encode(nonzero(508) + b"\x00"),
            b"\xff" + nonzero(254) + b"\xff" + nonzero(508)[254:] + b"\x01\x01",
        )
        # 509 bytes: two full blocks plus 1-byte remainder.
        self.assertEqual(
            encode(nonzero(509)),
            b"\xff" + nonzero(254) + b"\xff" + nonzero(508)[254:] + b"\x02" + nonzero(509)[508:],
        )
        # 253 bytes followed by zero: code 0xFE, block, then code 0x01.
        self.assertEqual(
            encode(nonzero(253) + b"\x00"), bytes([254]) + nonzero(253) + b"\x01"
        )
        # 254 bytes followed by zero: 0xFF + block, then 0x01 (empty block
        # carrying the implicit zero) + 0x01 (final empty block). The 0xFF
        # code asserts "no zero follows", so the trailing zero needs its
        # own code; otherwise it would be lost.
        self.assertEqual(
            encode(nonzero(254) + b"\x00"),
            b"\xff" + nonzero(254) + b"\x01\x01",
        )
        # 255 bytes followed by zero: 0xFF + block + 0x02 + byte + 0x01.
        self.assertEqual(
            encode(nonzero(255) + b"\x00"),
            b"\xff" + nonzero(254) + b"\x02" + nonzero(255)[254:] + b"\x01",
        )

    def test_decode_known_vectors(self):
        self.assertEqual(decode(b"\x01\x01"), b"\x00")
        self.assertEqual(decode(b"\x01\x01\x01"), b"\x00\x00")
        self.assertEqual(decode(b"\x03\x11\x22\x02\x33"), b"\x11\x22\x00\x33")
        block254 = bytes(range(1, 255))
        self.assertEqual(decode(b"\xff" + block254), block254)

    def test_malformed_raises(self):
        # Zero byte embedded in the frame.
        with self.assertRaises(ValueError):
            decode(b"\x02\x00\x01")
        with self.assertRaises(ValueError):
            decode(b"\x03\x11\x00\x33")
        # Code byte pointing past the end of the input.
        with self.assertRaises(ValueError):
            decode(b"\x05\x01\x02")
        with self.assertRaises(ValueError):
            decode(b"\x03\x11")  # claims 2 payload bytes, only 1 present
        # Empty input.
        with self.assertRaises(ValueError):
            decode(b"")

    def test_roundtrip_randomized(self):
        rng = random.Random(1234)
        for _ in range(2000):
            n = rng.randrange(0, 1001)
            density = rng.choice([0.0, 0.01, 0.1, 0.25, 0.5, 0.9, 1.0])
            data = bytes(
                0 if rng.random() < density else rng.randrange(1, 256)
                for _ in range(n)
            )
            enc = encode(data)
            self.assertNotIn(0, enc)
            self.assertEqual(decode(enc), data)

    def test_roundtrip_boundary_lengths(self):
        for n in (0, 1, 252, 253, 254, 255, 256, 507, 508, 509, 510, 762, 763):
            for trailing_zero in (b"", b"\x00"):
                data = bytes((i % 254) + 1 for i in range(n)) + trailing_zero
                enc = encode(data)
                self.assertNotIn(0, enc)
                self.assertEqual(decode(enc), data)


if __name__ == "__main__":
    unittest.main()