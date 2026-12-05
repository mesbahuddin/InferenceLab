All done. Summary of changes:

**crc.py** — fixed and extended:
- `crc16_ccitt_false(data, crc=0xFFFF)`: was doing a LSB-first loop with the wrong init handling; now implements CRC-16/CCITT-FALSE properly (MSB-first, poly 0x1021, init 0xFFFF, xorout 0). Check value `b'123456789'` → `0x29B1` ✓
- `crc16_xmodem(data, crc=0)`: CRC-16/XMODEM (MSB-first, poly 0x1021, init 0). Check → `0x31C3` ✓
- `crc16_kermit(data, crc=0)`: CRC-16/KERMIT (reflected, poly 0x8408, init 0). Check → `0x2189` ✓

All functions mask intermediate state to 16 bits, accept a chaining `crc` argument, and return 16-bit unsigned ints.

**tests/test_crc.py** — added check-value tests, empty-input tests, and chainability tests (`f(b, f(a)) == f(a + b)`) for all three functions, plus a custom-init chainability test. Also added `tests/__init__.py` so `python -m unittest discover -s tests -t .` works.

Result: 8 tests, all passing.