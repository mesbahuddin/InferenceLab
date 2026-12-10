Done. All 7 tests pass.

**Fixes in `ring.py`:**
- Tracked an explicit `count` field instead of inferring occupancy from head/tail — this fixes the "full buffer reports as empty" bug (`(head - tail) % capacity == 0` when full).
- `get()` now reads byte-by-byte with modular indexing instead of `self.buf[self.tail:end]`, which silently truncated reads that wrapped past the end.
- Added `peek(n)` (same bytes as `get(n)`, non-consuming).
- `put()` still writes at most the free space, never overwrites unread data.

**Tests:** added `tests/__init__.py` (needed for discovery) plus new tests covering the full buffer, wrap-around reads, peek (including wrap and zero-length), partial puts, and `free()`.