All 9 tests pass, plus exhaustive verification. Summary of changes:

**`cobs.py`**
- **`encode()`**: Fixed the crash on long non-zero runs. Blocks are now capped at 254 bytes and flushed with code `0xFF`, which in standard COBS carries no implied zero — so the next code byte follows directly. A zero byte following a full 254-run correctly gets its own `0x01` code (this was a subtle bug caught by the randomized test: otherwise the zero is silently dropped).
- **`decode()`**: Implemented per standard COBS:
  - Raises `ValueError` for a zero byte inside the data or a code byte pointing past the end of the frame.
  - Each code `c` emits the following `c-1` bytes; a non-final code with `c != 0xFF` adds an implied zero byte.

**`tests/test_cobs.py`** — added tests:
- Round-trips of 253/254/255/300/508/509/1000-byte runs (the original crash case) and long runs with zeros
- Exact encoding check for a 255-byte run (`0xFF` split)
- `ValueError` for zero-inside-data and code-past-end
- 200 randomized round-trips

I also added `tests/__init__.py` since `unittest discover` requires it.

Verified independently: `decode(encode(x)) == x` for all inputs up to length 3 over bytes 0–2 (and the `254+zero` edge case).