Done. Summary of changes:

**`crc.py`**
- Fixed `crc16_ccitt_false`: the old code tested the LSB and shifted right (reflected direction) while using the non-reflected polynomial 0x1021 — a hybrid that produces wrong values. Now it processes data MSB-first (XOR byte into the high byte, shift left, conditional XOR with 0x1021), masking to 16 bits. Check value for `b'123456789'` is now 0x29B1.
- Added `crc16_xmodem(data, crc=0)` — same polynomial, init 0x0000; check value 0x31C3.
- Added `crc16_kermit(data, crc=0)` — reflected algorithm with reflected poly 0x8408; check value 0x2189.
- All three are chainable by construction: the loop processes bytes sequentially, so `f(b, f(a)) == f(a + b)` holds. Results are always 16-bit unsigned ints.

**`tests/test_crc.py`** — added tests per algorithm: check value (`b"123456789"`), empty-input init value, 16-bit range, and chainability. Also added `tests/__init__.py` so `python -m unittest discover -s tests -t .` can import the package.

All 12 tests pass.