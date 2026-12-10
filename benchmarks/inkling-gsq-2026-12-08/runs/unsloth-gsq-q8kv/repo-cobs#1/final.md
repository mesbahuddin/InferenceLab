Done. Summary of the fixes in `cobs.py`:

1. **`encode()`** — capped blocks at 254 bytes and flushed the block the moment it reached the limit, so long runs of non-zero bytes (e.g. 300-byte dumps) emit a `0xFF` code + 254 bytes followed by the remainder instead of crashing with `bytearray.append(>255)`. Zeros are still implied by block boundaries, but a zero that lands right after a full-block flush emits an explicit empty block (`0x01`) so decode can distinguish continuation from a real zero. The final block is always emitted (even if empty), preserving trailing zeros.

2. **`decode()`** — implemented:
   - raises `ValueError` on a zero code byte, a code byte pointing past the end, or a zero byte inside a block;
   - reconstructs implied `0x00` separators after every non-full block that is followed by more bytes (full `0xFF` blocks are continuations of a split run and get no separator).

Also added `tests/__init__.py` (so `python -m unittest discover -s tests -t .` works) and new tests covering long runs, full-block-then-zero, consecutive/trailing zeros, malformed input, and random roundtrips.