Done. All 6 tests pass.

**`crc.py`** — rewritten:
- **Bug fixed:** the old code XORed each byte into the *low* bits and tested `crc & 1` against the non-reflected polynomial `0x1021` — a mix of reflected and non-reflected logic that produced neither CRC-16 standard. Now bytes are XORed into the high byte and the MSB is tested (true MSB-first), giving `0x29B1` for `b'123456789'` (verified against the stdlib `binascii.crc_hqx` over 500 random inputs).
- Two shared helpers, `_crc16_msb` / `_crc16_lsb`, both masking to 16 bits so results are always 16-bit unsigned ints.
- `crc16_ccitt_false(data, crc=0xFFFF)` — check `0x29B1`
- `crc16_xmodem(data, crc=0)` — check `0x31C3`
- `crc16_kermit(data, crc=0)` — reflected poly `0x8408`, check `0x2189`

**`tests/test_crc.py`** — extended with check values, default-vs-explicit-init agreement, empty-input behavior, 16-bit range for several inputs (including all 256 byte values), and three chainability tests: chunked chaining vs. full concatenation, byte-at-a-time vs. whole buffer, and chaining from arbitrary inits.

**Note:** I added an empty `tests/__init__.py` because `python -m unittest discover -s tests -t .` fails on this Python (3.14) with `ImportError: Start directory is not importable: 'tests'` — it requires the start directory to be a package when it differs from the top-level directory. Delete it if your runner prefers the directory un-packaged and invokes discovery from inside `tests/`.