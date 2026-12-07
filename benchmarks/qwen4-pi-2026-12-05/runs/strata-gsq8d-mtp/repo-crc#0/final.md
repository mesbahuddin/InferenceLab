Done. Summary of changes:

**`crc.py`** — fixed the bug and added the new functions:
- **Bug**: `crc16_ccitt_false` used the reflected LSB-first loop (`crc & 1`, shift right) with poly 0x1021, which is the Kermit algorithm, not CCITT-FALSE. Rewritten as the MSB-first, non-reflected loop (`crc ^= b << 8`, test `0x8000`, shift left, xor 0x1021), masked to 16 bits. Now `crc16_ccitt_false(b"123456789") == 0x29B1`.
- **`crc16_xmodem(data, crc=0)`** — same MSB-first core, init 0x0000 → check value `0x31C3`.
- **`crc16_kermit(data, crc=0)`** — LSB-first reflected core with reflected poly `0x8408`, init 0 → check value `0x2189`.
- All return 16-bit unsigned ints; all keep the `(data, crc=<init>) -> int` signature so they're chainable (`crc(a + b) == fn(b, fn(a, init))`), verified with random data.

**`tests/test_crc.py`** — expanded tests: check values for all three, empty-input inits, 16-bit range, chainability from default and arbitrary inits, and split-input continuation consistency.

**`tests/__init__.py`** — added (empty) so `python -m unittest discover -s tests -t .` can import the package.

Result: `Ran 5 tests ... OK`, check values `0x29b1` / `0x31c3` / `0x2189`.