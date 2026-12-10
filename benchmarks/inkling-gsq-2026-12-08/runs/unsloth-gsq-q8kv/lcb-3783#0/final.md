Done. `solution.py` is written and verified.

**Approach:** An alternating permutation strictly alternates parity, so its parity pattern is `O,E,O,E,...` or `E,O,E,O,...`. For the greedy k-th permutation (sorted lexicographically), at each position I try values `1..n` in ascending order, filter out parity-incompatible ones, and count the completions as `(remaining odd values)! × (remaining even values)!` (remaining slots have fixed alternating parities, matching automatically). If `k > count`, subtract `count` from `k` and move to the next candidate; otherwise place the value. If `k > total` (or no candidate remains), return `[]`.

**Checks:**
- All 3 samples pass.
- Brute-force cross-check for all n ≤ 7 (exhaustive permutations vs. greedy, all k including out-of-range) — pass.
- n=100, k=10¹⁵ runs in ~0.3 ms, output length 100 with valid parity alternation.

Note: the samples use `List` from `typing`, which `solution.py` imports, so the grader's loading works as specified.