All done. Summary of changes:

**`crc.py`**
- **Fixed `crc16_ccitt_false`**: the old implementation was reflected-LSB-first (checking `crc & 1`), which is not CCITT-FALSE. Rewrote it as the standard MSB-first algorithm: XOR the byte into the high byte of the register and shift left, using polynomial 0x1021 with masking to 16 bits. Init 0xFFFF, no reflection, xorout 0 — check value for `b'123456789'` is now `0x29B1`.
- **Added `crc16_xmodem(data, crc=0)`**: same MSB-first 0x1021 algorithm with init 0 → check value `0x31C3`.
- **Added `crc16_kermit(data, crc=0)`**: reflected algorithm — XOR the byte into the low byte, shift right, reflected polynomial 0x8408 → check value `0x2189`.
- All three are chainable (`crc16(b, crc16(a)) == crc16(a + b)`) since the register state flows through the `crc` parameter untouched, and all results are 16-bit unsigned ints.

**`tests/test_crc.py`** — expanded tests: check values for all three algorithms, empty-input behavior, 16-bit range for random data, and randomized chainability property tests. Also added `tests/__init__.py` so `python -m unittest discover -s tests -t .` can import the test package.

All 8 tests pass: `python -m unittest discover -s tests -t .`