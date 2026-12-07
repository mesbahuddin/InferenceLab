All 8 tests pass. Final state of the files:

**`cobs.py`** — two fixes:
1. **`encode()`**: the crash came from long non-zero runs overflowing the code byte. Now, when a block reaches 254 bytes it's flushed with a `0xFF` code (the standard COBS "no zero follows" marker) before handling the current byte, so runs of any length work and actual zeros aren't swallowed.
2. **`decode()`**: implemented per standard COBS — each code byte indicates the block length; a `0xFF` code means no implicit zero, any other code is followed by an implicit zero if more data remains. Raises `ValueError` for a zero byte inside the frame or a code byte pointing past the end.

**`tests/test_cobs.py`** — added tests: 300-byte non-zero run, 254-byte run split by a zero, both malformed-input cases, a seeded random roundtrip over 200 frames, and roundtrip of all 256 byte values. Also added `tests/__init__.py` so discovery with `-t .` works.