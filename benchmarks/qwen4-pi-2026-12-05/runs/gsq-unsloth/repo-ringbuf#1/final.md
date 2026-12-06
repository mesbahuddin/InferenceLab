Done. All 8 tests pass.

## Changes

**`ring.py`** — rewrote `RingBuffer`:
- **Full-buffer bug**: replaced `(head - tail) % capacity` (which yields 0 when the buffer is completely full) with an explicit `count` field, so `len()`/`free()` are exact at any fill level and `capacity` bytes can be stored.
- **Wrap-around read bug**: `get` previously did `self.buf[self.tail:end]`, which silently truncates when the read crosses the end of storage. Reads now concatenate the two segments (`buf[tail:]` + `buf[:overflow]`).
- **`put`** also handles wrap with two slice copies and still never overwrites unread data (writes only `min(len(data), free())` bytes, returns the count).
- **Added `peek(n)`** — returns the next `n` bytes in FIFO order without consuming; `get(n)` is now just `peek(n)` plus advancing `tail`/`count`. Public API (`put`, `get`, `free`, `len()`) unchanged.

**`tests/test_ring.py`** — added tests for: reporting full correctly, not overwriting unread data, partial writes when full, `get`/`put`/`peek` wrapping past the end, and `peek` not consuming.

**`tests/__init__.py`** — added (empty) so `python -m unittest discover -s tests -t .` can import the directory.