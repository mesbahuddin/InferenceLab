Done. **`solution.py`** is complete and verified.

## Approach

**Key insight:** Sort the distinct query starting values. Since ratings only ever increase, units (queries) preserve their relative order — and a contest `[L, R]` always hits a **contiguous block** of them (all units with rating in `[L, R]`, each getting exactly +1).

**Data structure:** Represent ratings as a difference array `d[i] = rating_i - rating_{i-1}` (always ≥ 0) inside a Fenwick tree. Then:

- **Find hits:** binary-lifting on the Fenwick tree finds `lo` = first unit with rating ≥ L and `hi` = last unit with rating ≤ R, in O(log m) each.
- **Apply contest:** a contiguous +1 block is just two point updates: `d[lo] += 1`, `d[hi+1] -= 1` (O(log m) each). Monotonicity guarantees the order invariant is preserved.
- **Final answers:** one linear prefix-sum pass over `d`, then a lookup per query.

Total complexity: **O((N + Q) log V)**.

## Verification
- All 3 samples produce correct output (diffs were only missing trailing newlines in the sample files).
- 8 randomized stress tests against a naive O(N·Q) simulator: all pass.
- Worst-case performance: N=2×10⁵, Q=3×10⁵ with adversarial wide/narrow ranges runs in **~0.8s**; a fully degenerate case (all contests `[1, 500000]`) runs in **0.17s**.