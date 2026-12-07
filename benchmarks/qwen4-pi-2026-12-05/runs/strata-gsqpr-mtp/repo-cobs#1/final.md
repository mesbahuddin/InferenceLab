All done. All 9 tests pass.

**Changes:**

**`cobs.py`**
- **`encode()` fix**: COBS limits non-zero runs to 254 bytes. When a block reached 254 bytes, I now emit a `0xFF` continuation code and start a new block, so the code byte never exceeds 255 (which previously crashed on 300-byte runs). The existing zero-splitting logic already matched standard COBS.
- **`decode()` implemented**: reads each code byte, copies the next `code - 1` bytes, and advances by `code`. After each segment that isn't the frame end, it re-inserts an implied `0x00` (absent when code == 255, meaning the run simply continues). Raises `ValueError` for a zero byte inside the data or a code byte pointing past the end.

**`tests/test_cobs.py`** — added coverage:
- 300-byte no-zero run (the crash case), runs of exactly 254/255/508 bytes
- all-zero data, no zeros ever appearing in encoded output
- both malformed-input `ValueError` cases (plus a check that `b"\x02\x11"` is valid, not malformed)
- 200 randomized roundtrips (`decode(encode(x)) == x`)

Also added `tests/__init__.py` so `python -m unittest discover -s tests -t .` works (required when top-level dir is `.`).