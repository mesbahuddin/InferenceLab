All 6 tests pass. Summary of changes:

**`ring.py`** — fixed the two data-loss bugs and added `peek`:
- **Full-buffer bug**: `len()` used `(head - tail) % capacity`, which is `0` when `head == tail` — indistinguishable between full and empty. Added a `count` field tracking bytes stored, so a completely full buffer correctly reports `len() == capacity`, `free() == 0`.
- **Wrap-around read bug**: `get()` used a plain slice `buf[tail:end]`, which came back short when reading past the end of storage. Added `peek(n)` that walks the buffer byte-by-byte with modular indexing; `get(n)` is now `peek(n)` followed by advancing `tail` and `count`.
- `put()` behavior unchanged in contract: writes only as many bytes as fit (`free()`), never overwrites unread data, returns the count written.

**`tests/test_ring.py`** — added tests for: full buffer not reporting empty, `put` never overwriting unread data and rejecting the overflow, reads that wrap past storage end, `peek` not consuming (including partial/over-long requests), and `peek` across a wrap.

Also added `tests/__init__.py` so `unittest discover` works.