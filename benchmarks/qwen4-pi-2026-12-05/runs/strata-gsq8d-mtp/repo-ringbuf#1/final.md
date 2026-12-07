All 11 tests pass. Summary of changes:

**`ring.py`** — fixed the two bugs and added `peek`:
- **Full-buffer bug**: `len()` previously computed `(head - tail) % capacity`, which is `0` when the buffer is completely full (head == tail). Now a `count` field tracks bytes stored, so `len()`, `free()`, and read/write bounds are all correct at full capacity.
- **Wrap-around read bug**: `get()` did `self.buf[tail:end]` without wrapping, so reads past the end of storage came back short. Added a `_slice()` helper that splits the read into up to two contiguous chunks and concatenates them.
- **`peek(n)`**: returns the same bytes `get(n)` would (FIFO order, wrap-aware, capped at available bytes) without consuming them — implemented by having `get()` call `peek()` then advance `tail`/decrement `count`.

The existing public API (`put`, `get`, `free`, `len()`) is unchanged; `put` still writes only as many bytes as fit and returns the count, never overwriting unread data.

**`tests/test_ring.py`** — added tests covering: full-buffer reporting, no overwrite on overflow put, wrap-around `get`, FIFO order across wrap, `peek` non-consumption, wrap-around `peek`, bounded peek/get, empty buffer, and empty put. Also added `tests/__init__.py` so `unittest discover -s tests -t .` works.