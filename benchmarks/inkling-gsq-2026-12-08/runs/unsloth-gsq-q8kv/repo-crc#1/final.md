Done. Summary:

**`crc.py`** — fixed `crc16_ccitt_false` and added two new functions, all with chainable `(data, crc=<init>) -> int` signature:
- `crc16_ccitt_false`: was LSB-first with poly 0x1021 (wrong); now MSB-first, poly 0x1021, init 0xFFFF, xorout 0. Check: `b'123456789'` → `0x29B1` ✓
- `crc16_xmodem`: MSB-first, poly 0x1021, init 0x0000. Check → `0x31C3` ✓
- `crc16_kermit`: reflected, poly reflected 0x8408, init 0x0000. Check → `0x2189` ✓

All mask results to 16 bits. `tests/__init__.py` was added so unittest discovery works, and `tests/test_crc.py` now includes the check values, init defaults, chainability, and 16-bit bounds. All 7 tests pass.