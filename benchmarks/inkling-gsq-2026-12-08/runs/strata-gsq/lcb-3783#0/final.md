Done. `solution.py` is written and verified.

**Approach:** Lexicographic rank-and-unrank. Precompute factorials up to n. At each position, try candidate values v in increasing order; the value's parity determines (for position 0) or must match (for later positions) the alternating parity pattern. For each valid candidate, count completions as `rem_odds! * rem_evens!` (valid only when the remaining odd/even slots in the fixed pattern match the remaining counts). If `k <= count`, take v; otherwise subtract and continue. If no candidate fits, return `[]`.

**Verification:**
- All 3 samples pass.
- Brute force (all permutations, filtered for adjacency parity, sorted) matches for every k (including out-of-range) for n = 1..8.
- n = 100 with k = 1, 10^15, 10^18, and k = total/total+1: valid alternating permutations, and `[]` beyond range. Runs in ~0 ms.

Edge cases handled: odd n (only odd-start patterns are feasible), k > total, k = 1, and n = 1.