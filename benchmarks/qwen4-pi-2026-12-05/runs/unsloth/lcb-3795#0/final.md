Done. `solution.py` is complete and passes all samples.

## Summary

**Problem:** Given `nums` and queries `[l, r, val]` (each query lets you decrement *any subset* of indices in `[l, r]` by `val`), find the minimum `k` such that after the first `k` queries `nums` can become all zeros, or `-1`.

**Key insight:** Since each query's subset choice is free and independent across indices (a query may decrement any subset of its range, with no constraint coupling indices), the problem **decomposes per index**: index `i` is satisfiable iff some subset of the queries covering `i` has vals summing exactly to `nums[i]` (a bounded subset-sum). Feasibility is **monotone** in `k` (more queries only add options), so I binary-search `k`.

**Implementation:**
- `feasible(k)`: builds per-value difference arrays over the first `k` queries, prefix-sums to get `counts[v][i]` (how many covering queries have val `v`), then for each index runs a **bitset bounded-knapsack** subset-sum (binary splitting over counts) to check `nums[i]` is reachable.
- Binary search `[0, q]` for the minimum feasible `k`; `-1` if even `k = q` is infeasible.

**Verification:**
- All 4 samples pass.
- Cross-checked the decomposition against a brute-force over all actual query-subset assignments on 3000 random small cases — 0 mismatches.
- Edge cases (already-zero, impossible, exact) correct.
- Fast on larger inputs (n up to 5000, q=1000) in milliseconds; the `-1` case short-circuits via a total-value precheck.