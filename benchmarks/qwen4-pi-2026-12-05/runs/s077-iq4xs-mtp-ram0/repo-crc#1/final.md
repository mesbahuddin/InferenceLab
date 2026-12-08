Done. Summary of changes:

**`crc.py`**
- Fixed `crc16_ccitt_false`: the original used an LSB-first (reflected) loop with the MSB-first polynomial 0x1021, which is wrong. It's now a proper MSB-first algorithm (XOR byte into the high byte, shift left, conditionally XOR poly), poly 0x1021, init 0xFFFF → check value **0x29B1** ✓
- Added `crc16_xmodem(data, crc=0)`: same MSB-first core, init 0 → check value **0x31C3** ✓
- Added `crc16_kermit(data, crc=0)`: reflected algorithm with reflected poly 0x8408, init 0 → check value **0x2189** ✓
- All functions mask to 16-bit unsigned and remain chainable: `f(b, f(a)) == f(a + b)` verified for all three.

**`tests/test_crc.py`** — expanded with tests for check values, empty inputs, 16-bit range, and chaining for all three functions. Added `tests/__init__.py` so `python -m unittest discover -s tests -t .` can import the directory.

All 6 tests pass.