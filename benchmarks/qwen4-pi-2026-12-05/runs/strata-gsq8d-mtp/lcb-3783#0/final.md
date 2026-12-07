Done. `solution.py` is complete and verified:

**Approach** (in `solution.py`):
- A valid permutation must strictly alternate parity (odd/even/odd/... or even/odd/even/...).
- Count completions combinatorially: after a prefix, if `r_o` odd and `r_e` even numbers remain and slots for odd/even positions are `slots_o`/`slots_e`, completions = `r_o! * r_e!` (capped at 10¹⁶ since k ≤ 10¹⁵ — cap comparisons are always safe).
- Greedily build the permutation position by position: try candidate values in ascending order; if the completion count ≥ k, fix it; otherwise subtract the count from k. Skip candidates with the wrong parity or mismatched remaining counts (count = 0).
- Total count check up front: `2·(n/2)!²` for even n, `((n+1)/2)!·((n-1)/2)!` for odd n; return `[]` if k exceeds it.

**Verification**:
- All 3 samples pass.
- Exhaustive brute-force comparison for all n = 1..9 and every valid k (plus out-of-range k) passes.
- `n=100, k=10¹⁵` runs in ~0.1 ms and produces a valid permutation; boundary cases (k = total+1 → `[]`, n=1) handled.