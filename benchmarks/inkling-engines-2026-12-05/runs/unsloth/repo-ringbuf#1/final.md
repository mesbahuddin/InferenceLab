Fixed. All 5 tests pass.

**Changes in `ring.py`:**
- Added a `count` field so `len()` reports the stored byte count correctly even when the buffer is completely full (previously `(head - tail) % capacity` wrapped to 0 when full).
- `get(n)` now reads byte-by-byte across the wrap boundary (previously sliced `buf[tail:tail+n]`, which came back short past the end).
- Added `peek(n)`: returns the first `min(n, len(r))` buffered bytes without consuming them.
- `put` never overwrites unread data (writes at most `free()` bytes); zero-capacity and wrap-around cases are handled; negative capacity raises `ValueError`.

**Tests:** added `tests/__init__.py` (needed for discovery) and new cases covering full/empty buffers, wrap-around `get`, and `peek` non-consuming semantics.