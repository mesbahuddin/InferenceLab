Done. Summary of changes:

**`ring.py`** — fixed both bugs and added `peek`:
- **Full-buffer bug**: `len()` was `(head - tail) % capacity`, which is `0` when head catches tail — i.e., a completely full buffer looked empty. Replaced with an explicit `count` field tracking bytes stored, so a full buffer correctly reports `capacity` and `free()` reports `0` (no overwrite of unread data).
- **Wrap-around read bug**: `get()` sliced `buf[tail:end]` without wrapping, so reads past the end came back short. Added a two-segment read shared by `get()` and the new `peek(n)`; `get()` now consumes via `peek()` and advances tail/count.
- Public API (`put`, `get`, `free`, `len()`) unchanged; `put()` still writes only as many bytes as fit and returns that count.

**`tests/test_ring.py`** — added tests for: full buffer reporting capacity, `put` never overwriting unread data, wrap-around `get`, refill after wrap, and `peek` (non-consuming, wrapping, empty-buffer edge case).

Note: I also added an empty `tests/__init__.py` because unittest discovery failed to import the `tests` directory otherwise.

All 6 tests pass, plus a 2000-trial randomized fuzz against a list-based reference model.