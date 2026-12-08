All done. Summary:

**Bug fix** (`crc.py`): The original code was a reflected (LSB-first) CRC using poly 0x1021, which is neither CCITT-FALSE nor XMODEM. Rewrote it as an MSB-first (non-reflected) algorithm, giving the correct check value `0x29B1` for `b'123456789'`.

**New functions** (same chainable `(data, crc=<init>) -> int` signature, always 16-bit):
- `crc16_ccitt_false(data, crc=0xFFFF)` — poly 0x1021, init 0xFFFF → check `0x29B1`
- `crc16_xmodem(data, crc=0)` — poly 0x1021, init 0x0000 → check `0x31C3`
- `crc16_kermit(data, crc=0)` — reflected, poly 0x8408, init 0 → check `0x2189`

**Tests** (`tests/test_crc.py`): added check-value, chainability, 16-bit-range, and empty-input tests (plus added `tests/__init__.py` so discovery works). All 4 tests pass via `python -m unittest discover -s tests -t .`.