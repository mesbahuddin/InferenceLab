All tests pass. Summary of changes:

**`cobs.py`**
1. **Fixed `encode()`** — COBS code bytes are limited to 0xFF (255), so a run of 254+ non-zero bytes overflowed the code value. Now the block is flushed with code `0xFF` (the standard "run full, no zero terminator" marker) every time it reaches 254 bytes, so arbitrarily long runs (like your 300-byte sensor dumps) encode correctly and the output never contains a 0x00.
2. **Implemented `decode()`** — walks the frame consuming `code` bytes at a time (`code byte + code-1 data bytes`), raises `ValueError` on a zero byte inside the data or a code that points past the end, and inserts the implied `0x00` between blocks (skipping it after `0xFF` codes, which have no terminator).

**`tests/test_cobs.py`** — added tests for: a 300-byte zero-free run, a 254-byte exact-max run, absence of 0x00 in encoded output, and both malformed-input cases (plus `tests/__init__.py`, needed for discovery on Python 3.14).

Verified with the required command `python -m unittest discover -s tests -t .` (7 tests OK) plus 4000 randomized fuzz roundtrips including zero-heavy data and boundary run lengths (253/254/255/508).