Done. `solution.py` is written and verified.

**Approach:** The operation reduces the number of `W`s by exactly 1 each time, so it terminates. A naive "find leftmost `WA` from scratch each step" is O(n²), so instead I maintain the set of current `WA` positions in a min-heap:
- Each step pops the smallest position and validates it (lazy deletion).
- Replacing `WA` → `AC` at position `i` only affects occurrences spanning `i` or `i+1`: the old one at `i` disappears, and a new one can appear at `i-1` (a `W` followed by the new `A`).
- Each step costs O(log n), and each position is pushed at most a bounded number of times, so total work is O(n log n) for n ≤ 3×10⁵.

**Verification:**
- All 3 samples match expected output.
- 300 random small inputs match a brute-force simulator.
- A random 300,000-char input runs in ~0.1 s.