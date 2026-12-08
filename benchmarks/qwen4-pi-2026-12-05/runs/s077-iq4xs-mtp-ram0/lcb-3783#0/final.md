All checks passed:

- **Sample**: ✅ all 3 cases
- **Exhaustive brute-force verification** (all n from 1 to 8, all valid k and k=total+1): ✅
- **Performance**: n=100, k=10¹⁵ runs in ~0.2ms

**How the solution works** (`solution.py`):

1. **Count check**: Total number of alternating permutations is `a!·b!` if n is odd (a=⌈n/2⌉ odd numbers, b=⌊n/2⌋ even numbers — the parity pattern is forced to O,E,…,O), and `2·a!·b!` if n is even. If `k > total`, return `[]`.
2. **Greedy construction**: At each position, collect candidates whose parity is compatible with alternation (forced by the previous choice, or free at the start if n is even), and whose remaining count exactly matches the required slot counts (odd numbers fill ⌈L/2⌉ slots). The number of completions for each candidate is `(a-1)!·b!` (odd choice) or `a!·(b-1)!` (even choice). Scan candidates in ascending order, subtracting the completion count from k until landing in a block, and use `divmod` to pick the correct value.

Since Python's integers are arbitrary precision, huge factorials (like 50!² ≈ 10¹²⁸) are handled without issue, and `k ≤ 10¹⁵` fits comfortably.