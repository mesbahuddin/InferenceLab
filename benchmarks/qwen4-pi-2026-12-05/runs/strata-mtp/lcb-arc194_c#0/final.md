Done. All three samples pass and the solution handles N=2×10⁵ in ~0.15s.

## Summary

**`solution.py`** solves the problem with the following derived theory:

**Key analysis:** Each operation's cost is the sum after flipping, so total cost = Σⱼ(prefix-adjusted flip contributions). The optimal schedule always has the structure:
1. Every mismatched position flipped exactly once (flipping a matched position or re-flipping a mismatch is never useful — proven via marginal-gain analysis: Δ for a P-type mismatch is always positive)
2. **Some matched positions with A=1 flipped twice** (a "−C" token early at a large weight, "+C" token late at a small weight) — this is what makes the problem non-trivial and was missed by naive approaches
3. Optimal ordering: all negative (1→0) flips first, sorted by **descending C** (largest C gets the largest weight `T−k+1`); then positive (0→1) flips, with the **largest C at the smallest weight** (weight = rank)

**Optimizing the double-flip set E:** proven (verified against exhaustive search and Dijkstra brute-force on 500+ random instances up to n=16, including tie-heavy and extreme-value cases) that E ⊆ matched-A=1 positions and the optimal E is a prefix of R sorted by descending C. The final algorithm computes cost incrementally over prefix size t=0..|R| using sorted arrays, prefix sums, and binary search — **O(N log N)** total.

Validation performed:
- All 3 samples pass (16, 0, 2867)
- Cross-checked against Dijkstra shortest-path brute force (over all possible flip sequences) on ~500 random instances (n ≤ 16) — zero mismatches
- Cross-checked incremental cost computation against exhaustive prefix evaluation on 40 mid-scale instances — zero mismatches
- N=200,000 runs in 0.15s