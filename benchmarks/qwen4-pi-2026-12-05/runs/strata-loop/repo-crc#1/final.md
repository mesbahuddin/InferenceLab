All done. Summary:

**`crc.py`** — fixed and extended:
- **Bug fix**: the old `crc16_ccitt_false` used an LSB-first reflected loop (`crc >> 1`, test `crc & 1`) with poly `0x1021`, which is a mixed-up scheme. Replaced with a proper MSB-first algorithm (`crc ^= b << 8`, test `crc & 0x8000`, mask to 16 bits) — the correct scheme for CCITT-FALSE. Check value now matches: `0x29B1`.
- **`crc16_xmodem(data, crc=0)`**: same MSB-first core, poly `0x1021`, init `0x0000` → check `0x31C3`.
- **`crc16_kermit(data, crc=0)`**: reflected LSB-first loop with reflected poly `0x8408`, init `0x0000` → check `0x2189`.

All results are 16-bit unsigned ints, and all three keep the chainable property `crc(data, crc(init, a)) == crc(init, a + b)` since the register is fed back directly with no final xor or reflection post-step.

**`tests/test_crc.py`** — expanded tests: empty-data init values, standard check values for all three, chainability (including arbitrary init values), 16-bit range for varied inputs, and a randomized chunked-chain test against the whole-buffer CRC. Also added `tests/__init__.py` so `unittest discover -s tests -t .` works.

All 5 tests pass (`python -m unittest discover -s tests -t .`).