All done. Summary of the fixes in `ring.py`:

**Bugs fixed**
1. **Full buffer reported as empty**: `len()` computed `(head - tail) % capacity`, which is 0 when full. Now a `self.count` tracks bytes stored, so a full buffer reports `capacity`, `free()` returns 0, and `put()` never overwrites unread data.
2. **Wrapped reads came back short**: `get()` used a plain slice `buf[tail:end]`, which stops at the end of storage when a read wraps. Reads are now done in two segments (to end of buffer, then from start), so a wrap returns all requested bytes in FIFO order.

**Added**
- `peek(n)` — returns the same bytes `get(n)` would, without consuming them (implemented so `get()` is just `peek()` plus index/count advance).

**Tests** (`tests/test_ring.py`, all 8 pass): full-buffer reporting, no-overwrite, wrapped reads, 100-cycle wrap fuzz-style test, non-consuming `peek` (including wrapping), and empty-buffer edge cases. Also added `tests/__init__.py` so `unittest discover` works.