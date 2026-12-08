Done. Summary of what was fixed:

**`ring.py`** — rewritten with an explicit `count` field instead of inferring occupancy from `(head - tail) % capacity`:
- **Full-buffer bug**: the old `__len__` computed `(head - tail) % capacity`, which returned 0 when the buffer was completely full (head == tail). Now `len()` returns the stored `count`, so a full buffer reports itself correctly.
- **Wrap-around read bug**: the old `get()` sliced `self.buf[self.tail:end]`, which silently returned a short result when the read spanned the end of storage. Now reads (and writes) split at the buffer boundary and concatenate the two segments.
- **`peek(n)`** added: returns the same bytes `get(n)` would, in FIFO order, without consuming them.
- Public API kept: `put`, `get`, `free`, `len()`; `put()` still writes as many bytes as fit and returns the count, never overwriting unread data.

**`tests/test_ring.py`** — added tests covering: full-buffer reporting, `put` never overwriting unread data, wrap-around reads/writes, multiple wrap cycles, `peek` (non-consuming, clamped, empty), and empty-buffer edge cases. Also added `tests/__init__.py` so `python -m unittest discover` works from this directory.

Verification:
- `python -m unittest discover -s tests -t .` → **8 tests, OK**
- A randomized fuzz test against a `deque` reference (500 random capacity/operation sequences) also passes.

One note: while debugging I chased a phantom — `bytearray` slice assignment briefly looked broken, but that was a misread of my own trace (the implementation was already correct at that point; only my test expectations were wrong). Final code is clean.