All samples pass. The task is complete.

## Summary

I wrote `solution.py` that solves the problem efficiently.

**The problem:** Repeatedly replace the leftmost `WA` substring with `AC` until none remain.

**Key observations:**
- Each `WA`→`AC` replacement reduces the count of `W` by exactly 1, so the process terminates in at most (#W) steps. But naive simulation (scan for leftmost `WA` each step) is O(n²) — too slow for n=3·10⁵.

**The efficient stack approach:**
- Process the string left-to-right, maintaining a stack of the resolved result.
- `W` → push `W` (never forms `WA` since the new top is `W`, not `A`).
- `A` → pop the trailing run of `W`s (count `k`), then push `A` followed by `k` `C`s. This captures the cascade: `W^k A` → `A C^k` (the leftmost absorbed `W` becomes `A`, the rest become `C`).
- Any other letter → push as-is.

This is O(n) total time (each `W` is popped at most once, so the trailing-`W` scans amortize to O(n)).

**Verification:**
- All 3 sample tests pass.
- 20,500 randomized tests against a brute-force leftmost-replacement reference (various alphabets, lengths up to 2000) — all match.
- Performance on max-size inputs (n=3·10⁵, including worst-case `W`·300000+`A` and block patterns): ~0.05s each.
- Output never contains `WA` (procedure correctly terminates) across all edge cases.