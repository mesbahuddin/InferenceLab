Done. `solution.py` is written and verified.

**Approach:** A naive simulation would rescan the string after each replacement (O(n²)). Instead, exploit two facts:
- Each operation replaces `WA` with `AC`, leaving length unchanged, so positions never shift — only chars at positions `i` and `i+1` change.
- A new `WA` can only appear at position `i-1` (spanning the left boundary), since the created chars are `AC`.

So I maintain a min-heap of positions `i` where `a[i]=='W' and a[i+1]=='A'`. Each step pops the leftmost candidate (discarding stale entries), performs the replacement in place, and pushes `i-1` if it became a `WA`. Total work is O(n log n) (≤ ~2n heap operations).

**Verification:**
- All 3 samples pass.
- 200 random strings (up to length 30) match a naive leftmost-scan simulator.
- Max-size inputs (300,000 chars, several worst-case shapes) run in ~0.08s.