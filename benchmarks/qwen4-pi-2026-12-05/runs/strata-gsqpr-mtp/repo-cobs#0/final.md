Both problems are fixed and verified.

## Summary

**`cobs.py`** — two changes:

1. **`encode()` fixed** for long non-zero runs. The original built one `block` for the entire run and appended `len(block)+1` as the code byte, which overflows a byte (crashes with `ValueError: byte must be in range(0, 256)`) once a run exceeds 254 bytes. The fix flushes a full 254-byte block with code `255` (0xFF, meaning "block full, no terminating zero, continue") and starts a fresh block. This keeps every code byte in 1..255 and follows standard COBS exactly. The 0x00 frame delimiter is still not appended.

2. **`decode()` implemented.** It walks the code/block pairs, copies `code-1` payload bytes per block, and reconstructs the implied 0x00 separators (a zero is inserted after each non-255 block when another block follows). It raises `ValueError` for malformed input:
   - a `0x00` byte anywhere inside the data (checked via `0 in data`), and
   - a code byte that points past the end (`end > n`).

**`tests/`** — added `tests/__init__.py` so the documented `python -m unittest discover -s tests -t .` command works, and extended `tests/test_cobs.py` with cases for long runs (253/254/255/508/509 bytes), long runs with zeros, no-zero-in-output, both malformed-input `ValueError` cases, and a 200-case random round-trip fuzz.

All 8 tests pass, plus an exhaustive 1–2 byte round-trip check and the 300-byte sensor-dump case from the task all round-trip correctly.