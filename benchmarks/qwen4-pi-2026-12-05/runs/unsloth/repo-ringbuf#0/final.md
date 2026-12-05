All tests pass. Summary of changes:

**`ring.py`** — fixed the two bugs and added `peek`:
- **Full-vs-empty bug**: `len()` used `(head - tail) % capacity`, which is 0 both when empty and when full. Replaced with an explicit `count` field tracking stored bytes; `free()` derives from it. `put()` still never overwrites unread data (writes only `min(len(data), free())` bytes) and returns the number written.
- **Truncated wrapping reads**: `get(n)` sliced `buf[tail:tail+n]` without wrapping. Now `get` delegates to a new **`peek(n)`**, which splits the slice at the end of storage and concatenates the two pieces (`buf[tail:] + buf[:end-capacity]`) — the same bytes `get` would return, without consuming them. `get` then advances `tail` and decrements `count`.
- Public API (`put`, `get`, `free`, `len()`) is unchanged, plus `peek`.

**`tests/test_ring.py`** — added tests for full-buffer `len`/`free`, no-overwrite, wrapped write+read round-trip, `peek` (including the wrap case, non-consuming behavior, and empty peek), and empty/oversized `put`. Also added `tests/__init__.py` so `unittest discover` can import the directory.