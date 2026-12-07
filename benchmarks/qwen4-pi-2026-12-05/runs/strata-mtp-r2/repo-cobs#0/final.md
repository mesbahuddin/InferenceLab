All 12 tests pass.

## Summary

**`cobs.py`** — rewrote both functions:

**`encode()` (bug fix)** — the crash was `out.append(len(block) + 1)` overflowing when a run of non-zero bytes exceeded 254 (`byte must be in range(0, 256)`), which is exactly the 300-byte sensor dump case. Blocks are now capped at 254 bytes, using the reserved `0xFF` code meaning *"no zero byte follows this block"* so long runs continue into the next block. Two subtle COBS details are handled:
- when a full 254-byte block is followed by a real zero, `0xFF` would swallow it, so an empty block carries the zero;
- since a zero is only emitted *between* blocks, a frame ending in `0x00` gets a final empty block (`encode(b"abc\x00") == b"\x03abc\x01"`).

**`decode()` (new)** — walks code bytes, emits `code - 1` data bytes, and re-inserts an implied `0x00` after each block whose code isn't `0xFF` and isn't the last block. Raises `ValueError` for a zero byte inside the frame and for a code byte pointing past the end.

Verified `decode(encode(x)) == x` exhaustively over all 3-byte inputs, over all runs `0…1199` of `0x00`/`0xff`/mixed patterns and 4000 random frames — and encoded frames never contain a `0x00`.

**`tests/`** — added `__init__.py` (discovery with `-s tests -t .` failed with `ImportError: Start directory is not importable` without it) and expanded `tests/test_cobs.py` with regression tests for long runs, the 254-byte boundaries, trailing zeros, exact vectors, and both `ValueError` cases.