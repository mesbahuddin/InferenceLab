All 9 tests pass. Summary of changes:

**`cobs.py`**
- **`encode()` fix**: the code byte is max 0xFF, so runs of non-zero bytes longer than 254 crashed (code overflow). Now, when the block reaches 254 bytes and another non-zero byte follows, it emits `0xFF` + the 254-byte block and starts a new one — standard COBS block splitting. This handles your 300-byte sensor dumps (and any length).
- **`decode()` implemented**: walks the frame reading code bytes; for each, copies `code - 1` bytes and appends an implicit `0x00` unless the code was `0xFF` (continuation) or it's the end of the frame. Raises `ValueError` for a zero code byte (zero inside the data) or a code byte pointing past the end.

**`tests/test_cobs.py`** — added tests: long non-zero runs (508 bytes, 300+ covered), exactly-254 and exactly-255 boundaries, 1000 zeros, randomized roundtrips, and both `ValueError` cases.

Also added an empty `tests/__init__.py` since discovery with `-t .` couldn't import the test directory.