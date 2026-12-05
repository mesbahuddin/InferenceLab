All 7 tests pass. Summary of changes:

**`ring.py`** — fixed two bugs and added `peek(n)`:
- **Full-buffer bug**: `len()` computed `(head - tail) % capacity`, which yields `0` when the buffer is exactly full. Replaced with an explicit `count` field tracking stored bytes, so a full buffer correctly reports `len() == capacity` and `free() == 0`. `put()` still writes only as many bytes as fit and never overwrites unread data.
- **Wrap-around read bug**: `get(n)` used a single slice `buf[tail:end]`, which came back short when the read spanned the end of the storage. Added `peek(n)` which concatenates the two slices (`buf[tail:] + buf[:end - capacity]`) when the read wraps; `get(n)` is now implemented in terms of `peek(n)` and then advances the tail.
- Public API (`put`, `get`, `free`, `len()`) is unchanged, plus the new `peek(n)` which returns up to `n` bytes in FIFO order without consuming them.

**`tests/test_ring.py`** — added tests for the full buffer, non-overwriting `put`, wrap-around reads, `peek` non-consumption, `peek` across the wrap point, and a 50-iteration wrap-around stress loop. Also added `tests/__init__.py` so `unittest discover -s tests -t .` can import the package.