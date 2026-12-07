Done. Summary of changes:

**`crc.py`** — the original used a reflected (LSB-first) shift loop with a non-reflected polynomial, which computes a different CRC entirely. Rewrote it:
- `crc16_ccitt_false(data, crc=0xFFFF)` — proper MSB-first algorithm, poly 0x1021 → check value `0x29B1` ✓
- `crc16_xmodem(data, crc=0x0000)` — same MSB-first core → check value `0x31C3` ✓
- `crc16_kermit(data, crc=0x0000)` — reflected algorithm with reflected poly 0x8408 → check value `0x2189` ✓

All three keep the chainable contract `f(b, f(a)) == f(a + b)` (the CRC register is fed directly without any final xorout), and all results are masked to 16-bit unsigned ints.

**`tests/test_crc.py`** — added tests for empty-data init values, standard check values, 16-bit range, chainability (including empty suffix), and chunked-vs-whole-data equivalence. Also added `tests/__init__.py` so `python -m unittest discover -s tests -t .` works.

All 6 tests pass, and the check values print as `0x29b1`, `0x31c3`, `0x2189`.