All tests pass. Summary of changes:

**`cobs.py`**
- **`encode()` fix**: the crash on long non-zero runs was a code-byte overflow — COBS code bytes can only express runs up to 254. Now when the block reaches 254 bytes it's flushed with a `0xFF` code byte, so 300-byte sensor dumps encode correctly (and the output never contains a 0x00).
- **`decode()` implemented**: reads each code byte, copies the following `code - 1` data bytes, and re-inserts the original `0x00` separator wherever a `code < 0xFF` block is followed by more data. Raises `ValueError` for a zero byte inside the data or a code byte pointing past the end.

**`tests/test_cobs.py`** — added tests: 300-byte non-zero run (with exact expected encoding), 254/255-byte boundaries, many consecutive zeros, empty frame, and both malformed-input error cases. Also added `tests/__init__.py` so `python -m unittest discover -s tests -t .` works.

Verified beyond the suite with exhaustive short inputs (all 6-byte combinations of `{0, 1, 255}`) and 2000 random round-trips up to 600 bytes — `decode(encode(x)) == x` holds everywhere, and `encode` output never contains 0x00.