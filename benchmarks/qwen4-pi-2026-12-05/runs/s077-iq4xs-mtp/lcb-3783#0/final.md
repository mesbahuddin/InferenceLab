All tests pass. The solution is in `solution.py`:

**Approach:**
1. **Count total** alternating permutations: with `o = ⌈n/2⌉` odds and `e = ⌊n/2⌋` evens, the total is `o!·e!` for odd `n` (must start odd) and `2·o!·e!` for even `n`. If fewer than `k` exist, return `[]`.
2. **Greedy construction**: build the permutation left to right. For each candidate value (ascending), placing it fixes the parity of all remaining slots (they must alternate, starting opposite). This determines required remaining odd/even counts; if the available counts match, the number of completions is `req_o!·req_e!`. If that count is `< k`, skip and subtract; otherwise commit to this candidate and continue.

Key insight: an alternating completion's count depends only on the parity pattern, so each position's candidate check is O(1) factorial lookups — no backtracking or enumeration needed.

**Verification:**
- All 3 samples pass
- Brute-force cross-checked against `itertools.permutations` for all `n` from 1–9 and every `k` (including out-of-range `k`)
- `n=100, k=10^15` runs in ~0.1 ms and produces a valid 100-element alternating permutation