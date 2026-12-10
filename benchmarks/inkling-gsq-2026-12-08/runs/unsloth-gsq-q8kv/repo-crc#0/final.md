All 10 tests pass. Summary of changes:

- **`crc.py`** — rewrote the three CRC-16 functions with the correct math:
  - `crc16_ccitt_false`: was doing a reflected algorithm with the wrong polynomial (`0x1021` with LSB-first shifting). Now: big-endian XOR (`b << 8`), MSB-first shifting (`crc & 0x8000`), poly `0x1021`, init `0xFFFF`. Check value `0x29B1` ✓
  - `crc16_xmodem`: same big-endian algorithm, init `0x0000`. Check value `0x31C3` ✓
  - `crc16_kermit`: reflected algorithm, poly `0x8408`, init `0x0000`. Check value `0x2189` ✓
  - All return 16-bit unsigned ints and chain (`fn(b, fn(a)) == fn(a + b)`).
- **`tests/__init__.py`** — added (empty) so the specified `python -m unittest discover -s tests -t .` command works (start dir must be importable).
- **`tests/test_crc.py`** — kept the empty-input test, added check-value, chainability, and 16-bit-range tests for all three functions.