All done. Summary of changes in `F:/.../s077-gsq-df2/repo-crc#0/work`:

**`crc.py`** — fixed and extended:
- **Bug**: the original CCITT-False implementation was reflected (shifted right, tested LSB), but CRC-16/CCITT-FALSE is non-reflected — MSB-first with `crc ^= b << 8`. Now it produces the standard check value `0x29B1` for `b'123456789'`.
- Added `crc16_xmodem(data, crc=0)` — same MSB-first core with init 0; check value `0x31C3` ✓.
- Added `crc16_kermit(data, crc=0)` — reflected variant using reflected poly `0x8408`, LSB-first; check value `0x2189` ✓.
- All return 16-bit unsigned ints (masked with `& 0xFFFF`) and share one core (`_crc16_ccitt_false`) so the chainability property `f(b, f(a)) == f(a + b)` holds for all three.

**`tests/test_crc.py`** — expanded tests: check values, empty-input inits, 16-bit range, and chaining (2- and 3-piece) for all three functions. Added `tests/__init__.py` so discovery works with `-t .`.

Test run: `python -m unittest discover -s tests -t .` → **5 tests, all OK**.