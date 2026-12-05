All checks pass. The `BrokenPipeError` was only from piping to `head` in my test, not the solution itself.

**Summary:**
- `solution.py` simulates the procedure with a stack: when 'A' arrives and there are k ≥ 1 'W's on top of the stack, the leftmost-first cascading replacements turn them into a single 'A' followed by k 'C's (e.g., `WWA` → `ACC`), which matches the repeated leftmost `WA`→`AC` operations. Runs in O(n).
- Verified against all 3 samples (content matches; expected files just lack a trailing newline).
- Verified against a brute-force naive simulation on 2000 random small strings — all correct.
- Handles 3×10⁵ input in ~0.12s.