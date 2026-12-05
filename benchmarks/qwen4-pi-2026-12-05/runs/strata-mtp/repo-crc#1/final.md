Done. All tests pass.

**Changes in `crc.py`:**
- **Fixed `crc16_ccitt_false`** — it was using a reflected (LSB-first) bit loop with a non-reflected polynomial, which produced garbage. Replaced with a proper MSB-first algorithm: `crc ^= b << 8`, then shift left with `^ 0x1021` on overflow, masked to 16 bits. Check value `b'123456789'` now gives `0x29B1`, init stays `0xFFFF` so it remains chainable.
- **Added `crc16_xmodem(data, crc=0)`** — same MSB-first loop with init 0; check value `0x31C3`.
- **Added `crc16_kermit(data, crc=0)`** — reflected loop using reflected poly `0x8408`; check value `0x2189`.

All return 16-bit unsigned ints and satisfy the chainability property `f(a + b) == f(b, f(a))`.

**Tests:** added `tests/test_crc_variants.py` covering check values, empty inputs, chainability for all three functions, and 16-bit range. Also added the missing `tests/__init__.py` so `python -m unittest discover -s tests -t .` works. Result: 5 tests, all OK.