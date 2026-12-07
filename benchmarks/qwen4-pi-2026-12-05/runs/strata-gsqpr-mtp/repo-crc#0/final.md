All 8 tests pass. Summary of changes:

**`crc.py`**
- **`crc16_ccitt_false`**: fixed — the old code was reflected (LSB-first with poly 0x1021), which is neither CCITT-FALSE nor XMODEM. Replaced with the MSB-first algorithm (XOR byte into high byte, shift left, XOR 0x1021 on 0x8000 overflow), init 0xFFFF → check value `0x29B1`.
- **`crc16_xmodem`** added: same algorithm, init 0x0000 → `0x31C3`.
- **`crc16_kermit`** added: reflected algorithm (XOR byte into low byte, shift right, XOR reflected poly 0x8408), init 0x0000 → `0x2189`.

All three keep the chainable `(data, crc=<init>) -> int` signature and return 16-bit unsigned ints (explicit masking).

**`tests/test_crc.py`** — extended with check values for all three, empty-input cases, a chainability test (`fn(a + b) == fn(b, fn(a))`), and 16-bit range assertions. Also added `tests/__init__.py` so `unittest discover -s tests -t .` works on this Python version.