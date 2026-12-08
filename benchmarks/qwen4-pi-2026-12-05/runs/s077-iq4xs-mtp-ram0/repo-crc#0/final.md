All done. Summary:

**Fix in `crc.py`:**
- `crc16_ccitt_false` was using a reflected (LSB-first) algorithm with a non-reflected polynomial — wrong direction. Rewrote it as MSB-first: XOR the byte into the high byte of the CRC, shift left, XOR 0x1021 when the top bit is set. Now returns 0x29B1 for `b'123456789'`.
- Added `crc16_xmodem(data, crc=0)` — same MSB-first algorithm with init 0 → check value 0x31C3.
- Added `crc16_kermit(data, crc=0)` — reflected: XOR byte into low byte, shift right, XOR reflected poly 0x8408 → check value 0x2189.
- All three mask to 16 bits, are chainable (`crc16_x(b, crc16_x(a)) == crc16_x(a + b)` holds since CRC of a stream equals the state carried through it), and return 16-bit unsigned ints.

**Tests (`tests/test_crc.py`):** added check-value tests for all three, empty-input tests, 16-bit range tests, and chainability tests. Added `tests/__init__.py` since the discovery command with `-t .` requires it.

`python -m unittest discover -s tests -t .` → 6 tests, all passing.