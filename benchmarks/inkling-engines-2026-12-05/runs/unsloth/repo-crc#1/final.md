Done. Summary of changes:

**`crc.py`** — fixed `crc16_ccitt_false` and added two more functions:
- `crc16_ccitt_false`: was broken (xored into the LSB and used a reflected-style loop with the MSB-first poly). Now uses the standard MSB-first algorithm: `crc ^= b << 8`, then 8 iterations of `crc = ((crc << 1) ^ 0x1021) & 0xFFFF` when the top bit is set. Returns 0x29B1 for `b'123456789'`.
- `crc16_xmodem`: same MSB-first algorithm, default init 0x0000 (check 0x31C3).
- `crc16_kermit`: reflected algorithm, `crc ^= b`, 8 iterations of `crc = (crc >> 1) ^ 0x8408` (poly 0x1021 reflected), init 0x0000 (check 0x2189).

All three are plain chainable state machines, so `fn(b, fn(a)) == fn(a + b)`, and all mask results to 16 bits.

**`tests/`** — added `tests/__init__.py` (needed for `discover -s tests -t .` to import) and expanded `tests/test_crc.py` with check-value tests, chainability tests per function, and 16-bit range checks. All 8 tests pass.