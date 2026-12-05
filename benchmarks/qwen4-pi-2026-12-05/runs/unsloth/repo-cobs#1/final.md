Done. Changes in `cobs.py`:

**encode() fix** — the original crash came from long runs of non-zero bytes: once `block` grew past 254 bytes, `len(block) + 1` overflowed the 0–255 code-byte range. Now the loop flushes the block with a `0xFF` code byte whenever it reaches 254 bytes, which is exactly what standard COBS requires (`cobs.py:12-15`).

**decode() implementation** — standard COBS decode:
- each `code` byte means "copy `code - 1` bytes, then insert one implied `0x00`"
- a `0xFF` code copies 254 bytes with no implied zero
- raises `ValueError` on a zero byte inside the data, on a code byte pointing past the end, and on empty input

**Tests** (`tests/test_cobs.py`) — added coverage for:
- 300-byte non-zero runs (the reported sensor-dump case)
- exact 253/254/255/256/507/508-byte run boundaries (code-split edges)
- long runs mixed with zeros, 300 zeros, malformed input (embedded zero, overlong code, empty)

Also added `tests/__init__.py` so `python -m unittest discover -s tests -t .` works. All 9 tests pass, plus a 5000-case randomized fuzz verified `decode(encode(x)) == x`.