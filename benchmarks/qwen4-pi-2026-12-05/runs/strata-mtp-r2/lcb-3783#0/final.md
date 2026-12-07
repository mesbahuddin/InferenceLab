All checks pass. 

**Solution:** `solution.py`

**Approach:**
1. **Feasibility**: Odds (⌈n/2⌉) and evens (⌊n/2⌋) must differ by at most 1 for a strictly alternating permutation to exist, else return `[]`.
2. **Key counting insight**: At each position, the candidate's parity forces the required parity pattern for all remaining positions. Given remaining odd/even counts and the forced slot requirements, the number of completions is exactly `remainingOdds! × remainingEvens!` (0 if counts don't match the slot needs) — no complicated DP needed.
3. **Ranking**: Build the permutation greedily left-to-right. For each unused candidate in ascending order (respecting the forced parity), compute the completion count (factorials capped at `10^15 + 1` since `k ≤ 10^15`) and pick the candidate where `k` falls; subtract counts otherwise.

**Complexity:** O(n²) time — runs in ~0.1 ms for n=100 with k=10^15, easily within limits.

**Validation:**
- All 3 samples pass
- Exhaustive brute-force cross-check for n=1..8, all k up to total count + 1 (out-of-range cases)
- n=100 and n=99 with k=10^15 produce valid alternating permutations