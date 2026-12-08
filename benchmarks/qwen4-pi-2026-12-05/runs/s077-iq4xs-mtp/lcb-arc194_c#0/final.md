Done. **`solution.py`** is complete and passes all samples (16, 0, 2867).

## Approach

**Key insight**: Total cost = Σₖ Cₖ·tₖ, where tₖ = number of post-operation states where Aₖ = 1. This decomposes the problem by bit type:
- **Down bits** (A=1,B=0): flipped once at op j → cost C·(j−1), so they belong in *early* slots ("left" flips)
- **Up bits** (A=0,B=1): flipped once at op j → cost C·(F−j+1), so they belong in *late* slots ("right" flips)
- **Equal-1 bits** (A=B=1): either untouched (cost C·F — expensive for high C!) or flipped **twice** (dropped early, restored late) — this was the crucial non-obvious piece; sample 1's naive per-bit-once strategy misses it
- An exchange argument shows an optimal schedule puts all left flips in the earliest slots (largest C first) and all right flips in the latest slots (smallest C first)

**Choosing which equal bits to flip**: I algebraically decomposed the total cost into pair-min terms over two multisets plus U·F (unflipped-E sum × total ops), then verified empirically (against Dijkstra brute force on ~900 random instances) that the optimal choice is always a **threshold set**: the r largest C values among equal bits, for some r.

**Implementation**: Sort E descending, add elements one by one, maintaining the cost incrementally with two Fenwick trees (coordinate-compressed) tracking count/sum of values ≤ c in each multiset. O(N log N) overall — runs in ~0.3s for N = 2×10⁵.

**Validation**: 
- All 3 samples ✓
- End-to-end against Dijkstra over the true state space on 900+ random instances (N up to 11, varied distributions incl. E-heavy/D-heavy/U-heavy, ties, C=1 edge cases) — 0 mismatches
- Edge cases: A=B (answer 0), N=1, all-same sequences ✓