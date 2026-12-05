All tests pass. Summary of changes:

**`cobs.py`**
- `encode()`: fixed the crash on long non-zero runs. Now uses a placeholder-code-byte block scheme that (a) finalizes the current block when a `0x00` byte is encountered, (b) flushes a block once it holds 254 data bytes (code `0xFF`, the maximum), and (c) writes the final block's code at the end. 300-byte zero-free runs now encode/decode correctly.
- `decode()`: implemented standard COBS. Reads each code byte; raises `ValueError` if the code byte is `0x00` (zero byte inside the data) or if `pos + code > len(data)` (code points past the end). A block with code `0xFF` is a continuation with no implied zero byte; any other block followed by more data means the original data contained a `0x00`.

**`tests/__init__.py`** — added so `python -m unittest discover -s tests -t .` works.

**`tests/test_cobs.py`** — added regression tests: 300/1000-byte zero-free runs, mixed long-runs with zeros, and both decode `ValueError` conditions.

Verified: fuzz roundtrips (5000 random frames, lengths 0–300), 300/1000/5000-byte runs with and without embedded zeros, and error cases.