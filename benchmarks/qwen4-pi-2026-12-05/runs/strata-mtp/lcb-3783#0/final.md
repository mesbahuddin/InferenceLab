Done. `solution.py` is complete and verified.

## Approach

An alternating permutation requires odd/even parities to strictly alternate. With `O = ⌈n/2⌉` odds and `E = ⌊n/2⌋` evens:

1. **Build the permutation position by position.** At each step try candidate values in ascending lexicographic order (after the first position, only the parity opposite the previous element is allowed).
2. **Count completions in O(1):** once a parity is fixed for a position, the rest of the parity pattern is forced, so the number of valid completions is `o! * e!` (remaining odds/evens) when the forced pattern fits the counts, else `0`.
3. **Rank-skipping:** if `k > completions`, subtract and move to the next candidate; otherwise the answer starts with that value.

This makes each position scan at most ~n values with O(1) work each → ~10⁴ operations total, easily handling n=100 and k up to 10¹⁵ (big-int factorials up to 100! are cheap).

## Verification
- All 3 samples pass: `[3,4,1,2]`, `[3,2,1]`, `[]`
- Exhaustive brute-force comparison against all permutations for every n ≤ 9 and all k (including out-of-range) — **PASS**
- Large-n checks: k=1, k=total, k=total+1, and random k values all produce valid alternating permutations — runs in <0.1 ms