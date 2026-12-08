All tests pass. Summary of changes:

**`cobs.py`**
1. **Fixed `encode()`** for long runs: when the accumulated block reaches 254 bytes (the max encodable run), it's flushed with a `0xFF` code byte ("run continues, no zero here") and a new block starts. Previously `len(block) + 1` could overflow past 255, producing invalid/incorrect output for the 300-byte zero-free dumps.
2. **Implemented `decode()`** per standard COBS:
   - reads each code byte; `code - 1` data bytes follow
   - any code other than `0xFF` implies a `0x00` separator byte (appended unless the frame ended)
   - raises `ValueError` on a zero byte anywhere in the input (code byte or inside a block) and when a code byte points past the end of the frame.

**`tests/test_cobs.py`** — added tests for the 300-byte zero-free frame, 254/255/508/509-byte runs, zeros at block boundaries, both malformed-input cases, empty frames, and 200 random roundtrips verifying `decode(encode(x)) == x` and that encoded output never contains `0x00`.

**`tests/__init__.py`** — added (empty) because `unittest discover` wouldn't import the tests directory otherwise in this environment.