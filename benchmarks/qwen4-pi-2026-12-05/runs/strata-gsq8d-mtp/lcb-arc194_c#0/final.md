Done. **`solution.py`** is complete and passes all samples.

## Approach

**Key reformulation:** Total cost = Σₖ Cₖ · (number of operations after which bit k equals 1). Analyzing this (validated against exhaustive Dijkstra brute-force on thousands of small cases) shows the optimal strategy has a two-phase structure:

1. **Phase 1 — all 1→0 flips** (bits with A=1,B=0, plus optionally "recycled" bits with A=1,B=1 flipped down early), performed in **descending C order**. A bit flipped at position j contributes `C·j`.
2. **Phase 2 — all 0→1 flips** (bits with A=0,B=1, plus recycled bits flipped back up), in **ascending C order**. A bit at position j of a phase of size M contributes `C·(M−j)`.

**The subtlety (what sample 3 teaches):** bits with A=1,B=1 would otherwise be 1 during *every* operation, costing `C·M`. It can pay off to flip such a bit down early and back up late ("recycle" it). Choosing which to recycle is a threshold problem: the optimal set is always the top-k bits by C (verified exhaustively). Using an exact incremental delta formula

`Δ(c) = 2·S₀ + Σ{d1 < c} + Σ{e0 < c} − c·(#{d1 < c} + #{e0 < c} + 1)`

processing case-1 bits in descending C order, I compute Total(Tₖ) for every k in O(n log n) and take the minimum.

**Verification:**
- All 3 samples correct (16, 0, 2867)
- 600 randomized end-to-end tests (N ≤ 7) match brute-force shortest-path exactly
- N = 200,000 worst case runs in ~0.13s