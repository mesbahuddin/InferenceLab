All 6 tests pass. Summary of changes:

**`ring.py`** — fixed both bugs and added `peek`:
- **Full buffer read as empty**: `__len__` used `(head - tail) % capacity`, which is 0 when head == tail after filling the buffer. Now a `count` field tracks stored bytes explicitly; `len()` returns it, `put()` increments it, `get()` decrements it. A full buffer of size N now reports `len() == N` and `free() == 0`.
- **Short wrapped reads**: `get()` used `self.buf[tail:end]`, which returns nothing past the end of storage when a read wraps. Now it concatenates the two segments: `buf[tail:capacity] + buf[0:end-capacity]`.
- **New `peek(n)`**: returns the same bytes `get(n)` would (including across a wrap) without consuming or advancing state.
- Public API (`put`, `get`, `free`, `len()`) is unchanged; `put` still writes only as many bytes as fit and never overwrites unread data.

**`tests/test_ring.py`** — added tests for full-buffer reporting, no-overwrite on put, wrapped reads, mixed wrap put/get, and `peek`. Also added `tests/__init__.py` so discovery works (the repo path contains a `#`, which otherwise broke unittest's import of the start directory).