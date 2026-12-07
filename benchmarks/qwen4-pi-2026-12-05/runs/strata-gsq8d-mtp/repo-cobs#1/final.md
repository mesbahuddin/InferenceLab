Done. Summary of changes:

**`cobs.py`**
- **`encode()` fix**: runs of non-zero bytes longer than 254 crashed because the code byte is capped at `0xFF` (254 bytes per block). Now when a block reaches 254 bytes it's flushed immediately with a `0xFF` code byte, so arbitrarily long runs (e.g. 300-byte sensor dumps) encode correctly.
- **`decode()` implemented**: walks code bytes; each code `n` covers `n-1` payload bytes, and a code other than `0xFF` with more data after it restores the implied zero byte. Raises `ValueError` for a zero byte anywhere in the input (code position or inside a block) and for a code byte pointing past the end.

**`tests/test_cobs.py`**
- Added tests: 508-byte zero-free run, exact 254/255-byte run boundaries (`0xFF` splitting), zeros around long runs, encoded output never contains `0x00`, both `ValueError` cases, and a 200-case random round-trip fuzz. Also added `tests/__init__.py` so `unittest discover -s tests -t .` works.

Verification: `python -m unittest discover -s tests -t .` → 10 tests OK, plus an exhaustive round-trip check over all byte strings up to length 3 and 500 random frames with zeros sprinkled.