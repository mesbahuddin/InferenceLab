All tests pass. The solution is in `solution.py`:

**Approach** — direct k-th permutation construction (no enumeration):
- `count(o, e, next_parity)`: number of valid completions given `o` remaining odds, `e` remaining evens, and the parity required at the next position. It's `o! * e!` if the counts match the alternating pattern, else 0 (factorials capped at 2×10¹⁸ since k ≤ 10¹⁵).
- At each position, iterate remaining candidates in ascending order; candidates of the wrong parity are skipped, others contribute `count(...)`. If the count is less than k, subtract and move on; otherwise fix that candidate and continue with the flipped parity.
- If total valid permutations < k, return `[]`.

Verification:
- All 3 samples pass.
- Brute-force cross-checked against all `itertools.permutations` for n = 1..8 with every valid k (plus out-of-range k values).
- `permute(100, 10**15)` runs in ~0.05 ms and produces a valid alternating permutation.