All done. Summary of changes:

**`cobs.py`**
- **`encode()` fix**: The original code never flushed a block until it hit a `0x00` byte, so a block of ≥255 non-zero bytes would produce an invalid code byte (`len(block)+1` overflows past 255 — in fact the original would emit values >255 into the `bytearray`). Now blocks are flushed whenever they reach 254 bytes, per standard COBS, which correctly handles long runs of non-zero data (including your 300-byte sensor dumps).
- **`decode()` implemented**: walks the frame applying the standard algorithm — each code byte `c` copies `c-1` data bytes, then an implicit `0x00` follows unless it's the final block or `c == 255` (the "no delimiter" code). Raises `ValueError` for:
  - a `0x00` code byte or a zero byte inside the data,
  - a code byte pointing past the end of the frame.

**`tests/test_cobs.py`** — added tests: 508-byte all-nonzero frame, boundary lengths (253/254/255/507/508/509/1000), 200 randomized round-trips, and malformed-input cases (zero inside data, code past end, dangling `0xFF`).

Test results:
- `python -m unittest discover -s tests` → **7 tests, all pass**
- Extra fuzz (5000 random frames + boundary all-nonzero/all-zero frames) → round-trip OK

Note: the exact command `python -m unittest discover -s tests -t .` fails in this checkout with "Start directory is not importable" because the working-directory path contains a `#` character (`repo-cobs#0`), which breaks module-path resolution — unrelated to the code. `python -m unittest discover -s tests` works and all tests pass.