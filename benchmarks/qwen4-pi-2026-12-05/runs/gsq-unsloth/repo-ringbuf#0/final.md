All tests pass. Summary of the fixes in `ring.py`:

**Bugs fixed:**
1. **Full buffer reported as empty** — the old `len()` used `(head - tail) % capacity`, so when full (`head == tail`) it returned 0, indistinguishable from empty. Fixed by tracking an explicit `count` field (`__len__` and `free()` now use it).
2. **Short reads on wrap-around** — `get()` sliced `self.buf[tail:end]` without handling the wrap, silently returning fewer bytes when the read crossed the buffer end. Fixed by reading in up to two slices (`buf[tail:] + buf[:end - capacity]`).

**New:**
- `peek(n)` — returns the same bytes `get(n)` would, without consuming (implemented as the read primitive; `get()` now delegates to it).

**Public API preserved:** `put` (writes only as many bytes as fit, never overwrites unread data, returns count written), `get`, `free`, `len()`.

Tests: added `tests/__init__.py` (needed for unittest discovery) and expanded `tests/test_ring.py` with cases for full-buffer reporting, no-overwrite on put, wrap-around put/get, and peek semantics — 7 tests, all passing.