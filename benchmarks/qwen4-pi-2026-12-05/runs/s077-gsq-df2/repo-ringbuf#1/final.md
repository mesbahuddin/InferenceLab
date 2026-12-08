All 8 tests pass. Summary of changes:

**`ring.py`** — fixed both data-loss bugs and added `peek`:
- **Full-buffer bug**: `len()` previously used `(head - tail) % capacity`, which reports 0 when the buffer is completely full (head == tail). Replaced with an explicit `count` field, so `len()`, `free()`, `put()`, and `get()` all behave correctly at full capacity.
- **Short wrap reads**: `get()` used a plain slice `buf[tail:end]`, which comes back short when the read crosses the end of storage. Reads/writes now go through a `_slice`-style two-part copy that handles the wrap (`ring.py`).
- **New `peek(n)`**: returns the same bytes `get(n)` would, without consuming them (`ring.py`).
- Public API preserved: `put`, `get`, `free`, `len()`.

**`tests/test_ring.py`** — added tests for the full buffer, partial puts when full, no-overwrite of unread data, wrapping writes, wrapping reads, peek semantics, and empty-buffer edge cases. Also added `tests/__init__.py` so `unittest discover` works with `-t .`.