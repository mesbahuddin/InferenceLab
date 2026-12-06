Done. The solution is in `solution.py`:

**Approach:** Use a stack, processing the string left to right in O(n). Key insight: an occurrence of `WA` can only be created when an `'A'` is pushed onto a stack whose top is `'W'` (since replacements never change character order relative to future merges). When an `'A'` arrives with `k` trailing `'W'`s on the stack, the cascade of leftmost replacements transforms `W^k A` into `A` followed by `k` `'C'`s (e.g., `WWA → WAC → ACC`).

**Verification:**
- All 3 samples pass exactly (no extra newline).
- 300 randomized tests against a naive leftmost-replacement brute force — all match.
- Performance: 300k-character input in ~0.06s, well within limits.