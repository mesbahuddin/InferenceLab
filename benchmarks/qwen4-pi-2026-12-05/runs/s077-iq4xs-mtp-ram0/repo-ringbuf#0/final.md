All 7 tests pass. Summary of changes:

**`ring.py`** — fixed the two data-loss bugs and added `peek`:
1. **Full-reports-empty bug**: `len()` used `(head - tail) % capacity`, which is 0 when head wraps back to tail on a full buffer. Replaced with an explicit `_count` field, so a full buffer correctly reports `len() == capacity` and `free() == 0`.
2. **Short wrapped reads**: `get()` used a single slice `self.buf[tail:end]`, which came back short when the read spanned the end of the storage. `peek(n)`/`get(n)` now copy byte-by-byte with `(tail + i) % capacity` wrapping, so reads that wrap around return the full data in FIFO order.
3. **New `peek(n)`**: returns the bytes `get(n)` would return without consuming them (built with the same wrapping copy; `get` now delegates to `peek`).

Public API kept intact: `put`, `get`, `free`, `len()`, plus new `peek`.

**`tests/test_ring.py`** — added tests for: full buffer reports non-empty/zero free, put on full is a no-op, reads/writes that wrap past the end, peek non-consumption (including n > available and n = 0), and peek on wrapped data. Also added `tests/__init__.py` so `python -m unittest discover -s tests -t .` can import the tests directory.