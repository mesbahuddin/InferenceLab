Done. All 9 tests pass, plus a 10,000-case fuzz check.

**Changes:**

**`cobs.py`**
- **`encode()` fix**: when the non-zero block reaches 254 bytes, it now emits a `0xFF` code byte plus the block and starts a new block — this is the standard COBS handling of max-size blocks, which previously caused a code-byte overflow crash on long non-zero runs (your 300-byte sensor dumps).
- **`decode()` implementation**: reads each code byte, copies `code - 1` payload bytes, and inserts an implied `0x00` between blocks (only when the code byte isn't `0xFF`, meaning more blocks follow). Raises `ValueError` for:
  - a `0x00` byte inside the frame
  - a code byte whose length runs past the end of the data

**`tests/test_cobs.py`** — added tests for long non-zero runs (508 bytes), roundtrips at boundary lengths (253–255, 508, 1000), all-zero data, no-zero-bytes guarantee in encoded output, both `ValueError` cases, and empty input.

**`tests/__init__.py`** — added empty file; required for `python -m unittest discover -s tests -t .` to make the directory importable.