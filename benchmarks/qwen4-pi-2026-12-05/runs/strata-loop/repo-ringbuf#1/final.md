All 6 tests pass. Summary of changes:

**`ring.py`** — fixed two bugs and added `peek`:
1. **Full-reported-as-empty**: `len()` used `(head - tail) % capacity`, which is 0 when the buffer is completely full (head wraps back onto tail). Now tracks an explicit `count` of stored bytes, so a full buffer reports its full length.
2. **Short wrapped reads**: `get()` sliced `self.buf[tail:end]` without handling the case where the read crosses the end of storage. Reads are now done via `peek()`, which concatenates the two segments when wrapping. `put()` already never overwrites unread data (it limits writes to `free()`); that still holds.
3. **Added `peek(n)`**: returns up to `n` bytes in FIFO order without consuming them; `get(n)` is now just `peek(n)` plus advancing `tail`/`count`. Public API (`put`, `get`, `free`, `len()`) unchanged.

**`tests/test_ring.py`** — kept the original test and added coverage for full-buffer length/free, partial put with no overwrite, wrapped reads, non-consuming peek, and wrapped peek. Also added `tests/__init__.py` so `unittest discover` can import the package.