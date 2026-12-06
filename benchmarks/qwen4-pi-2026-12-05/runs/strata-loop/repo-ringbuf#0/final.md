All 7 tests pass. Summary of the fixes:

**`ring.py`**
1. **Full-buffer bug**: `__len__` used `(head - tail) % capacity`, which returns 0 when the buffer is completely full (head == tail). Added an explicit `count` field tracking stored bytes; `__len__`, `free()`, and `put()` now use it, so a full buffer correctly reports `capacity` bytes.
2. **Wrap-around read bug**: `get(n)` sliced `buf[tail:tail+n]`, which silently truncated when the read wrapped past the end. Added `peek(n)` that handles the wrap by concatenating `buf[tail:]` + `buf[:remainder]`; `get(n)` now calls `peek(n)` and advances `tail`/`count`, so reads never come back short.
3. Public API preserved: `put`, `get`, `free`, `len()`, plus new `peek(n)` (non-consuming).

**`tests/test_ring.py`** — added tests for: full buffer reporting correctly, partial `put()` when full, never overwriting unread data, wrap-around `get`, `peek` (consuming and non-consuming), wrap-around `peek`, and empty `peek`. Also added `tests/__init__.py` so `unittest discover -s tests -t .` works from this directory.