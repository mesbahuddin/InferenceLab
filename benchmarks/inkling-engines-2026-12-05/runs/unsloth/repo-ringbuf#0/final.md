All tests pass. Summary of changes:

**`ring.py`** — rewritten:
- Added explicit `count` field; `__len__` now returns the real number of stored bytes (previously `(head - tail) % capacity`, which reads as 0 when full).
- `get(n)` now copies bytes via modular indexing instead of a raw slice (`buf[tail:tail+n]` could run past the end), advances tail, and decrements count.
- `put(n)` writes at most `free()` bytes and never overwrites unread data; count is updated consistently.
- Added `peek(n)`: returns the same bytes `get(n)` would, without consuming them.
- Capacity 0 is handled safely (`put` writes nothing; `get`/`peek` return `b""`).

**`tests/`** — added `__init__.py` (needed for discovery with `-t .`) and 8 new edge-case tests (full-buffer len/free/no-overwrite, wraparound get, interleaved ops, peek non-consuming, zero/negative/oversized requests, empty capacity, FIFO ordering). The original `test_basic` is untouched.

Note: `tests/` was missing `__init__.py`, which made `python -m unittest discover -s tests -t .` fail with "Start directory is not importable".