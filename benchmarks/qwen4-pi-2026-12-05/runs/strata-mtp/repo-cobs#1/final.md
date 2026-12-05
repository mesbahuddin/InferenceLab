Done. Summary of changes in `cobs.py`:

**encode() fix** — the crash was a code-byte overflow: `len(block) + 1` exceeds 255 once a block reaches 255 bytes. Now, when a block fills to 254 bytes, it's flushed with code `0xFF` (the standard signal for "block full, no zero followed") and a new block starts.

**decode() implementation** — standard COBS decoding: each code byte specifies the length of the following data block (`code - 1` bytes); an implicit `0x00` is inserted after every block except when the code is `0xFF` or the block ends the frame. Raises `ValueError` for:
- a zero byte inside the frame data
- a code byte whose block runs past the end of the input

**tests/test_cobs.py** — added tests: 300-byte zero-free run, 253/254/255/508/509-length boundaries, runs of zeros, mixed data, malformed-input `ValueError` cases, and a seeded random round-trip test. Also added `tests/__init__.py` so `unittest discover` works.

All 10 tests pass with `python -m unittest discover -s tests -t .`, and `decode(encode(x)) == x` holds for empty, all-zero, zero-free, and random data.