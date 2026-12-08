All done. Summary of changes:

**`ring.py`** — fixed both data-loss bugs and added `peek`:
- **Full-reports-empty bug**: `__len__` used `(head - tail) % capacity`, which is `0` when the buffer is completely full (head == tail). Now the buffer tracks a `count` field, so `len()`, `free()` are exact, and `put()` can never overwrite unread data (it only writes `min(len(data), free())` bytes).
- **Short wrap-around reads**: `get()` sliced `buf[tail:end]`, which silently truncates when the read crosses the end of storage. Both `put()` and `get()` now split the copy into two segments (up to end of storage, then wrapped to index 0).
- **New `peek(n)`**: returns the bytes `get(n)` would return without consuming them (via a shared `_read()` helper).
- Public API unchanged: `put`, `get`, `free`, `len()` all preserved; `peek` added.

**`tests/test_ring.py`** — kept the original test and added tests for: full-buffer accounting, no-overwrite-on-full, wrap-around writes/reads, wrap-around while full, `peek` non-consumption, and empty-buffer edge cases.

Tests: `python -m unittest discover -s tests -t .` → **7 tests, OK**. (I added `tests/__init__.py` — without it, unittest discovery failed because the workspace path contains `#`, which the loader can't handle for namespace-style discovery.)