Done. Summary of changes:

**`ring.py`** — fixed the ring buffer:
- Added a `count` field so `__len__`/`free()` no longer rely on `(head - tail) % capacity`, which reported a full buffer as empty.
- `put()` now writes across the end-of-storage wrap correctly (splits into up to two slices), writes only as many bytes as fit, and never overwrites unread data.
- `get(n)` handles reads that wrap past the end of the storage, returning up to `n` bytes in FIFO order and consuming them.
- Added `peek(n)`, which returns the same bytes `get(n)` would without consuming them.
- Public API kept: `put`, `get`, `peek`, `free`, `len()`.

**`tests/test_ring.py`** — added tests for: full buffer not reporting empty, partial writes / no overwriting, wrapped `get` (both wrap-past-end and head-wrapped cases), and `peek` not consuming. Also added `tests/__init__.py` so `unittest discover` works.

All 6 tests pass (`python -m unittest discover -s tests -t .`), plus a randomized fuzz test against a reference list implementation passed.