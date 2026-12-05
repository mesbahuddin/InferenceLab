All done. Summary of changes:

**`cobs.py`** — rewrote both functions to follow standard COBS:
- `encode()`: emits code bytes followed by runs of up to 254 non-zero bytes. A run of exactly 254 bytes uses code `0xFF` (frame continues, no implicit zero); zeros are encoded implicitly by the following code byte. This fixes the crash on long non-zero runs (e.g., the 300-byte sensor dumps) that overflowed the old `len(block) + 1` code byte.
- `decode()`: implemented per spec — walks code bytes, copies `code - 1` data bytes per segment, inserts an implicit `0x00` after each non-final segment, and handles `0xFF` segments (254 bytes, no implicit zero). Raises `ValueError` for a zero byte inside the frame, a code byte pointing past the end, or empty input.

**`tests/test_cobs.py`** — added tests for: 300-byte zero-free runs, long zero runs, mixed long runs, the 253/254/255/508/509-byte boundaries, known COBS vectors, `ValueError` cases (zero byte, code past end, `0xFF` truncated, empty frame), and an exhaustive roundtrip over all byte strings of length ≤ 3 over `{0,1,2}`. Also added `tests/__init__.py` so `unittest discover -s tests -t .` works.

Result: all 11 tests pass, plus a 2000-case randomized roundtrip check (`decode(encode(x)) == x`) across runs up to 600 bytes.