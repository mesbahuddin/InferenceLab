Done. The solution is in `solution.py`.

**Approach:** Since adjacent elements must differ in parity, the parity pattern of the whole permutation is determined by the first element's parity. I build the permutation greedily, position by position:

- At each position, try candidates in increasing order (respecting the parity constraint vs. the previous element).
- For each candidate, count how many valid completions exist in that branch: after placing a number, the remaining odd/even numbers must exactly fill the alternating odd/even slots, giving `odd_rem! * even_rem!` completions (0 if counts don't match).
- If `k > cnt`, subtract and move to the next candidate; otherwise commit to this candidate.
- Return `[]` if no candidate can accommodate `k` (fewer than k permutations exist).

**Verification:**
- All 3 samples pass.
- Exhaustive brute-force comparison for all n ≤ 8 (all k), plus randomized checks for n = 9..12 — all match.
- n=100, k=10¹⁵ runs in <1ms with a valid alternating permutation.