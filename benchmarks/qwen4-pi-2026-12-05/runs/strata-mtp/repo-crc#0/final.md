All tests pass. Summary of changes:

**`crc.py`**
- **Bug fix**: the CCITT-FALSE loop was LSB-first (`crc & 1`) while XORing the unreflected poly 0x1021 — a mismatch. Rewrote as a proper MSB-first algorithm (`crc ^= b << 8`, test `0x8000`, shift left), giving check value `0x29B1` for `b'123456789'`.
- **Added `crc16_xmodem(data, crc=0)`**: same MSB-first loop, init 0 → `0x31C3`.
- **Added `crc16_kermit(data, crc=0)`**: LSB-first reflected loop with reflected poly 0x8408 → `0x2189`.
- All remain chainable via the `crc` parameter (bitwise CRC over `a + b` with initial `crc` equals running the loop twice), and results are masked to 16-bit unsigned ints.

**`tests/test_crc.py`** — expanded to cover check values for all three, empty-data inits, chainability, and 16-bit range.

**`tests/__init__.py`** — added (empty), since `unittest discover -s tests -t .` couldn't import the directory without it.