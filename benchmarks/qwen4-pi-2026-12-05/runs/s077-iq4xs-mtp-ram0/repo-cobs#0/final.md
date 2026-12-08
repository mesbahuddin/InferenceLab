Done. Summary of changes:

**`cobs.py`**
1. **`encode()` fixed** — when a run of non-zero bytes reaches 254, it now flushes a `0xFF` code byte and starts a new block, so long runs no longer overflow the code byte (the original crash/corruption cause). Zero-byte flushing was already correct.
2. **`decode()` implemented** — walks the frame: each code byte `c` skips a block of `c-1` bytes; a code byte `< 0xFF` is followed by an implicit zero separator unless it's the final block. Raises `ValueError` for:
   - a `0x00` byte inside the data,
   - a code byte whose block extends past the end of the frame.

**`tests/test_cobs.py`** — added tests: a 510-byte zero-free run (regression for bug 1), exact 254-byte block boundary, and both malformed-input cases. Also added `tests/__init__.py` so `unittest discover` works on this setup.

All 6 tests pass, plus a 1000-case randomized `decode(encode(x)) == x` fuzz check succeeded.