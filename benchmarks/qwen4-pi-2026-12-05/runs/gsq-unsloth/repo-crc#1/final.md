Done. Summary of changes:

**`crc.py`**
- **Fixed `crc16_ccitt_false`**: the old code used reflected (LSB-first) math with poly 0x1021, which is wrong for CCITT-FALSE. Now it XORs the byte into the high byte and shifts MSB-first, masked to 16 bits. Check value `crc16_ccitt_false(b'123456789') == 0x29B1` ✅
- **Added `crc16_xmodem(data, crc=0)`**: same MSB-first algorithm with init 0 → check `0x31C3` ✅
- **Added `crc16_kermit(data, crc=0)`**: LSB-first reflected algorithm with reflected poly 0x8408, init 0 → check `0x2189` ✅
- All three are chainable (`crc(b, crc(a)) == crc(a+b)`) and always return 16-bit unsigned ints (masked, and incoming `crc` is masked too).

**`tests/test_crc.py`**
- Added tests for all three check values, empty-input init values, chainability for each function, and 16-bit range.

Also added `tests/__init__.py` — `unittest discover` couldn't import the `tests` directory without it. All 10 tests pass:

```
Ran 10 tests in 0.001s
OK
```