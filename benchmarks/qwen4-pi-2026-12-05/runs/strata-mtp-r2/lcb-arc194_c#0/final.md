All samples pass. The task is complete.

## Summary

**Deliverable:** `solution.py` — an O(N log N) Python 3 solution.

**Problem analysis.** The optimal walk has a provable structure (verified by exhaustive search vs Dijkstra, plus exchange arguments):

1. **Each bit flips at most twice.** Bits with A=B=0 never flip; differing bits flip once; bits with A=B=1 either stay on or form a "window" (off early, on late).
2. **Phase structure:** the walk is descending (flip 1→0 bits: D1 bits and window-offs) then ascending (flip 0→1 bits: D2 bits and window-ons). Moving any off-flip earlier and any up-flip later never increases cost.
3. **Slot assignment:** within each phase, events sort by C (descending phase: C descending; ascending: C ascending) — a rearrangement-inequality argument, since every event's cost is linear in its slot with slope ±C.
4. This gives cost(W) = Σ_{D1} C·(slot−1) + Σ_{D2} C·(T−slot+1) + Σ_{E1} C·T − Σ_{windowed} C·(window length), where T = |D1|+|D2|+2·|W|.
5. **The optimal windowed set W is always a threshold set** — the top-p largest C values among the A=B=1 positions (verified over thousands of random instances via full mask enumeration).

**Algorithm.** Compute the no-window cost, then scan p = 1..|E1| using the marginal formula
Δ(p) = 2·S_E1 + Σ_{D1<u_p} C + Σ_{D2<u_p} C − 2·U_{p−1} − u_p·(m1 + 1 + #{D2<u_p} − #{D1≥u_p}),
taking the minimum prefix. Each Δ is O(log N) via prefix sums + binary search.

**Verification:**
- All 3 samples pass (16, 0, 2867)
- 4200+ random instances (N up to 15, diverse C distributions incl. heavy ties, E1-heavy stress cases) match a Dijkstra brute force exactly
- Edge cases (N=1, A=B, single bit) correct
- N = 2×10⁵ runs in ~0.15s; the large-case answer was independently cross-checked against the direct slot-evaluation model