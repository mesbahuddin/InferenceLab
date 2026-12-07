import random
import unittest

from crc import crc16_ccitt_false, crc16_kermit, crc16_xmodem

MASK16 = 0xFFFF


def ref_ccitt_false(data, crc=0xFFFF):
    """Independent bit-by-bit reference (table-free, MSB first)."""
    crc &= MASK16
    for byte in bytes(data):
        for i in range(7, -1, -1):
            bit = (byte >> i) & 1
            top = (crc >> 15) & 1
            crc = (crc << 1) & MASK16
            if top ^ bit:
                crc ^= 0x1021
    return crc


def ref_xmodem(data, crc=0):
    crc &= MASK16
    for byte in bytes(data):
        for i in range(7, -1, -1):
            top = (crc >> 15) & 1
            crc = (crc << 1) & MASK16
            if top ^ ((byte >> i) & 1):
                crc ^= 0x1021
    return crc


def ref_kermit(data, crc=0):
    crc &= MASK16
    for byte in bytes(data):
        crc ^= byte
        for _ in range(8):
            if crc & 1:
                crc = (crc >> 1) ^ 0x8408
            else:
                crc >>= 1
    return crc & MASK16


FUNCTIONS = (crc16_ccitt_false, crc16_xmodem, crc16_kermit)


class TestCheckValues(unittest.TestCase):
    def test_ccitt_false_check(self):
        self.assertEqual(crc16_ccitt_false(b"123456789"), 0x29B1)

    def test_xmodem_check(self):
        self.assertEqual(crc16_xmodem(b"123456789"), 0x31C3)

    def test_kermit_check(self):
        self.assertEqual(crc16_kermit(b"123456789"), 0x2189)


class TestEmptyInput(unittest.TestCase):
    def test_ccitt_false_empty(self):
        self.assertEqual(crc16_ccitt_false(b""), 0xFFFF)

    def test_xmodem_empty(self):
        self.assertEqual(crc16_xmodem(b""), 0x0000)

    def test_kermit_empty(self):
        self.assertEqual(crc16_kermit(b""), 0x0000)


class TestChainability(unittest.TestCase):
    SAMPLES = (
        b"",
        b"a",
        b"123456789",
        b"\x00\x01\x02\xfe\xff",
        b"The quick brown fox jumps over the lazy dog",
        bytes(range(256)),
    )

    def test_chain_all_splits(self):
        for func in FUNCTIONS:
            init = func(b"")
            for a in self.SAMPLES:
                for b in self.SAMPLES:
                    # every split point of a+b, including 0 and len(a+b)
                    joined = a + b
                    for k in range(len(joined) + 1):
                        self.assertEqual(
                            func(b, func(a)),
                            func(joined),
                            msg=f"{func.__name__} split {k} of {a!r}+{b!r}",
                        )
                        # same split, expressed on the joined buffer
                        self.assertEqual(
                            func(joined[k:], func(joined[:k])),
                            func(joined),
                            msg=f"{func.__name__} split {k} of {a!r}+{b!r}",
                        )

    def test_chain_incremental(self):
        for func in FUNCTIONS:
            init = func(b"")
            data = b"123456789"
            running = init
            for byte in data:
                running = func(bytes([byte]), running)
            self.assertEqual(running, func(data))


class TestRange(unittest.TestCase):
    def test_random_data_in_range(self):
        rng = random.Random(20261205)
        for func in FUNCTIONS:
            for _ in range(200):
                data = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 64)))
                value = func(data)
                self.assertIsInstance(value, int)
                self.assertTrue(0 <= value <= MASK16, f"{func.__name__}: {value}")
                self.assertTrue(0 <= func(data, rng.randrange(1 << 32)) <= MASK16)


class TestInputTypes(unittest.TestCase):
    def test_bytearray_and_memoryview(self):
        data = b"123456789"
        for func in FUNCTIONS:
            expected = func(data)
            self.assertEqual(func(bytearray(data)), expected)
            self.assertEqual(func(memoryview(data)), expected)
            self.assertEqual(func(memoryview(bytearray(data))[1:5]), func(data[1:5]))

    def test_chained_types(self):
        for func in FUNCTIONS:
            self.assertEqual(
                func(memoryview(b"456"), func(b"123")),
                func(b"123456"),
            )


class TestKnownVectors(unittest.TestCase):
    def test_single_bytes_match_reference(self):
        rng = random.Random(7)
        for byte_value in list(range(256)):
            data = bytes([byte_value])
            self.assertEqual(crc16_ccitt_false(data), ref_ccitt_false(data))
            self.assertEqual(crc16_xmodem(data), ref_xmodem(data))
            self.assertEqual(crc16_kermit(data), ref_kermit(data))
        for _ in range(50):
            data = bytes([rng.randrange(256)])
            self.assertEqual(crc16_ccitt_false(data), ref_ccitt_false(data))
            self.assertEqual(crc16_xmodem(data), ref_xmodem(data))
            self.assertEqual(crc16_kermit(data), ref_kermit(data))

    def test_random_matches_reference(self):
        rng = random.Random(99)
        for _ in range(50):
            data = bytes(rng.randrange(256) for _ in range(rng.randrange(0, 33)))
            self.assertEqual(crc16_ccitt_false(data), ref_ccitt_false(data))
            self.assertEqual(crc16_xmodem(data), ref_xmodem(data))
            self.assertEqual(crc16_kermit(data), ref_kermit(data))
            self.assertEqual(
                crc16_ccitt_false(data, 0x1234), ref_ccitt_false(data, 0x1234)
            )

    def test_specific_single_byte_vectors(self):
        # Hand-computed against the reference bit-by-bit algorithms.
        self.assertEqual(crc16_ccitt_false(b"\x00"), 0xE1F0)
        self.assertEqual(crc16_xmodem(b"\x00"), 0x0000)
        self.assertEqual(crc16_kermit(b"\x00"), 0x0000)
        self.assertEqual(crc16_ccitt_false(b"\x01"), 0xF1D1)
        self.assertEqual(crc16_xmodem(b"\x01"), 0x1021)
        self.assertEqual(crc16_kermit(b"\x01"), 0x1189)

    def test_known_kermit_and_ccitt_vectors(self):
        # Standard "The quick brown fox..." digest (CRC-16/KERMIT check).
        self.assertEqual(crc16_kermit(b"The quick brown fox"), 0x8550)


class TestExplicitInitChain(unittest.TestCase):
    def test_default_equals_explicit_init(self):
        for func, init in (
            (crc16_ccitt_false, 0xFFFF),
            (crc16_xmodem, 0x0000),
            (crc16_kermit, 0x0000),
        ):
            self.assertEqual(func(b"hello"), func(b"hello", init))

    def test_resumed_init_equivalence(self):
        data = b"123456789"
        for func in FUNCTIONS:
            mid = len(data) // 2
            head = func(data[:mid])
            self.assertEqual(func(data[mid:], head), func(data[:mid] + data[mid:]))


if __name__ == "__main__":
    unittest.main()
