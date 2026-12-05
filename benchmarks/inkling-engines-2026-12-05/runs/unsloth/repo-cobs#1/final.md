Done. Here's what I changed:

**`cobs.py`**
- `encode()`: previously appended `len(block) + 1` directly, which crashes once a run of non-zero bytes exceeds 254 bytes (code byte must fit in a byte and blocks are capped at 254 bytes per standard COBS). Now it flushes a block as soon as it reaches 254 bytes (code `0xFF`) and emits the final block only when appropriate (non-empty trailing block, a data ending in `0x00`, or empty input) so frames like a 254-byte run aren't given a spurious trailing `0x01`.
- `decode()`: implemented. Raises `ValueError` on a zero byte anywhere in the frame or on a code byte whose payload points past the end of the frame. It re-inserts a `0x00` after every non-full block that is followed by more frame data; a `0xFF` code means the block was split (254 bytes) and no zero followed in the original data.

**`tests/`**
- Added `tests/__init__.py` (empty) so `python -m unittest discover -s tests -t .` works.
- Added a `TestCobsFixed` class covering: the 300-byte sensor dump (long non-zero runs), roundtrips for edge cases (`b""`, `b"\x00"`, trailing zeros, 254/255-byte runs), malformed input (zeros inside the frame, code bytes past the end), and no extra trailing block at the 254-byte boundary.

`python -m unittest discover -s tests -t .` → 7 tests, OK; plus a 2000-case random fuzz over `decode(encode(x)) == x` passes.