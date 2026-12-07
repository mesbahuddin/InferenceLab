Here's a summary of the fixes:

**Bug 1 — Full buffer reported as empty:** The old `__len__` used `(head - tail) % capacity`, which equals 0 both when the buffer is empty and when it's completely full (head wraps back to equal tail). Fixed by adding an explicit `count` field that tracks how many bytes are stored.

**Bug 2 — Wrap-around reads came back short:** The old `get` did `self.buf[self.tail:end]` where `end = tail + n`. When `end` exceeded the buffer size, the slice was silently truncated. Fixed by extracting a `_read_bytes` helper that splits the read into two chunks when it crosses the end of storage: `buf[tail:]` + `buf[:remainder]`.

**New feature — `peek(n)`:** Returns the same bytes that `get(n)` would return but does not advance `tail` or decrement `count`.

The public API (`put`, `get`, `free`, `len()`) is preserved, and `peek` is added alongside it.