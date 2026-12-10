Fixed. Changes:

- `ring.py`: tracks an explicit `count` instead of deriving length from `(head - tail) % capacity` (which misreported a full buffer as empty). `put` writes at most `free()` bytes and returns the actual count; `get`/`peek` read via modulo-indexed positions, so reads wrapping past the end return all stored bytes in FIFO order. Added `peek(n)` which reads without consuming. Existing API (`put`, `get`, `free`, `len()`) preserved.
- Added `tests/__init__.py` (required for unittest discovery with `-t .`) and 5 new tests in `tests/test_ring.py` covering: full-buffer reporting, wraparound reads, peek non-consuming, zero capacity, and partial puts/over-requested reads.

All 6 tests pass:
```
Ran 6 tests in 0.000s
OK
```