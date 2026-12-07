All tests pass. Summary of the fix:

**`ring.py` bugs fixed:**
1. **"Full reads as empty"**: `__len__` used `(head - tail) % capacity`, which is 0 when the buffer is completely full. Added a `count` field tracking bytes stored; `len()` and `free()` now use it, so the buffer holds exactly `capacity` bytes.
2. **Short wrap-around reads**: `get()` sliced `buf[tail:end]` without wrapping. Added a shared read path that splits the slice when it crosses the end of storage.
3. **New `peek(n)`**: returns the same bytes `get(n)` would return, without consuming (no tail/count update). `get()` is implemented on top of `peek()`.

Public API preserved: `put`, `get`, `free`, `len()` (plus the new `peek`).

**Tests (`tests/test_ring.py`)**: added coverage for full-buffer length/free, put never overwriting unread data, wrap-around reads, and peek (including non-consumption and empty buffer). Also added `tests/__init__.py` so `unittest discover -s tests -t .` can import the package.